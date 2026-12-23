"""API HTTP + JSON."""
import asyncio
import json
import config as C


class BadRequest(Exception):
    pass


def number(body, key, default=None):
    v = body.get(key, default)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        raise BadRequest("pole '%s' musi byc liczba" % key)
    return v


class Api:
    def __init__(self, robot, sonar, wifi):
        self.robot, self.sonar, self.wifi = robot, sonar, wifi

    def side(self, s):
        k = C.MM_PER_TURN / 360
        return {"position_deg": round(s.position) % 360 if s.ready else None, "speed": round(s.speed * k, 1), "distance_mm": round(s.total * k), "ready": s.ready}

    def status(self):
        r = self.robot
        e = r.sync_error
        return {"left": self.side(r.left), "right": self.side(r.right), "sync": {"active": r.sync_active, "error_deg": None if e is None else round(e)},
                "obstacle_mm": self.sonar.mm, "moving": r.now != [0.0, 0.0], "fault": r.fault, "task": r.task}

    def move(self, b):
        v = [number(b, "left"), number(b, "right")]
        for x in v:
            if abs(x) > C.MAX_SPEED or 0 < abs(x) < C.MIN_SPEED:
                raise BadRequest("predkosc: 0 albo od %d do %d mm/s, minus = do tylu" % (C.MIN_SPEED, C.MAX_SPEED))
        t = number(b, "time_s", C.MOVE_TIME)
        if not 0.1 <= t <= C.MOVE_TIME_MAX:
            raise BadRequest("time_s: od 0.1 do %d" % C.MOVE_TIME_MAX)
        return self._started(self.robot.move(v[0], v[1], t))

    def _started(self, ok):
        if not ok:
            return 409, {"error": "przeszkoda blizej niz %d mm: cofnij sie albo skrec z back = true" % C.OBSTACLE_STOP_MM, "obstacle_mm": self.robot.obstacle}
        return 200, {"ok": True, "task": self.robot.task}

    def _value(self, b, key, lo, hi):
        """liczba dodatnia albo ujemna o wielkosci lo..hi i predkosc zadania"""
        x, v = number(b, key), number(b, "speed", C.TASK_SPEED)
        if not lo <= abs(x) <= hi:
            raise BadRequest("%s: od %s do %s, plus albo minus" % (key, lo, hi))
        if not C.MIN_SPEED <= v <= C.MAX_SPEED:
            raise BadRequest("speed: od %d do %d mm/s" % (C.MIN_SPEED, C.MAX_SPEED))
        return x, v

    def walk(self, b):
        x, v = self._value(b, "distance_mm", 5, C.WALK_MAX)
        return self._started(self.robot.walk(x, v)) if self.robot.left.ready and self.robot.right.ready else self._unknown()

    def turn(self, b):
        x, v = self._value(b, "angle_deg", 2, C.TURN_MAX)
        back = b.get("back", False)
        if not isinstance(back, bool):
            raise BadRequest("back: true albo false")
        return self._started(self.robot.turn(x, v, back)) if self.robot.left.ready and self.robot.right.ready else self._unknown()

    def _unknown(self):
        return 409, {"error": "polozenie nog nieznane: najpierw /move obiema stronami przez ok. 1,5 obrotu, np. 20 mm/s przez 8 s, az ready = true"}

    def set_wifi(self, b):
        ssid, pw = b.get("ssid"), b.get("password", "")
        if not isinstance(ssid, str) or not 1 <= len(ssid.encode()) <= 32:
            raise BadRequest("ssid: od 1 do 32 znakow")
        if not isinstance(pw, str) or (pw and not 8 <= len(pw.encode()) <= 63):
            raise BadRequest("password: od 8 do 63 znakow albo puste dla sieci otwartej")
        self.robot.stop()
        self.wifi.request(ssid, pw)
        return 202, {"ok": True, "info": "lacze z " + ssid + "; gdy sie nie uda, wroce do poprzedniej sieci"}

    def handle(self, method, path, raw, key=None):
        routes = {"/status": {"GET": lambda b: (200, self.status())}, "/move": {"POST": self.move},
                  "/walk": {"POST": self.walk}, "/turn": {"POST": self.turn},
                  "/stop": {"POST": lambda b: (self.robot.stop(), (200, {"ok": True}))[1]},
                  "/wifi": {"GET": lambda b: (200, self.wifi.info()), "POST": self.set_wifi}}
        path = path.split("?")[0]
        if C.API_KEY and key != C.API_KEY and path != "/stop":
            return 401, {"error": "brak albo zly klucz w naglowku X-Key"}
        r = routes.get(path)
        if not r:
            return 404, {"error": "nie ma takiego adresu", "adresy": sorted(routes)}
        if method not in r:
            return 405, {"error": "uzyj " + " albo ".join(sorted(r))}
        try:
            body = json.loads(raw) if raw else {}
            if not isinstance(body, dict):
                raise ValueError
        except ValueError:
            return 400, {"error": "tresc musi byc obiektem JSON"}
        try:
            return r[method](body)
        except BadRequest as e:
            return 400, {"error": str(e)}

    async def _request(self, reader):
        line = (await reader.readline()).decode().split()
        if len(line) < 2:
            return None
        size, key = 0, None
        for _ in range(40):
            h = (await reader.readline()).decode().strip()
            if not h:
                break
            k, _, v = h.partition(":")
            if k.lower() == "content-length":
                size = int(v)
            elif k.lower() == "x-key":
                key = v.strip()
        if not 0 <= size <= 1024:
            return 413, {"error": "za dluga tresc"}
        raw = await reader.readexactly(size) if size else b""
        return self.handle(line[0], line[1], raw, key)

    async def client(self, reader, writer):
        try:
            try:
                res = await asyncio.wait_for(self._request(reader), 5)
            except (ValueError, UnicodeError):
                res = 400, {"error": "niezrozumiale zapytanie"}
            if res:
                data = json.dumps(res[1]).encode()
                writer.write(("HTTP/1.1 %d %s\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % (res[0], "OK" if res[0] < 300 else "Error", len(data))).encode() + data)
                await asyncio.wait_for(writer.drain(), 5)
        except (OSError, EOFError, asyncio.TimeoutError):
            pass
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass
