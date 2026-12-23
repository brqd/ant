"""API przez prawdziwe polaczenie TCP; WiFi i sprzet udawane."""
import sys, os, types, json, asyncio, tempfile
sys.path.insert(0, os.path.abspath("pico")); os.chdir(tempfile.mkdtemp())
async def _ms(n): await REAL(n / 1000 * .01)
REAL = asyncio.sleep; asyncio.sleep_ms = _ms
NETS = {"Dom": "haslo-domowe", "Telefon": "inne-haslo", "Otwarta": None}
class WLAN:
    def __init__(s, k): s.k, s.on, s.net, s.cfg = k, False, None, {}
    def active(s, v): s.on = v; s.net = s.net if v else None
    def connect(s, ssid, pw=None): s.net = ssid if ssid in NETS and NETS[ssid] == pw else None; s.bad = s.net is None
    def disconnect(s): s.net = None
    def isconnected(s): return s.net is not None
    def status(s, p=None): return [] if p else -2 if s.bad else 3
    def config(s, **k): s.cfg.update(k)
    def ifconfig(s): return ("192.168.4.1" if s.k else "192.168.1.50",)
sys.modules["network"] = types.SimpleNamespace(WLAN=WLAN, STA_IF=0, AP_IF=1, country=lambda c: 0, hostname=lambda h: 0)
import config as C; import settings; from api import Api; from gait import Robot; from wifi import Wifi
async def main():
    robot, wifi = Robot(), Wifi(); api = Api(robot, types.SimpleNamespace(mm=412), wifi); srv = await asyncio.start_server(api.client, "127.0.0.1", 0); port = srv.sockets[0].getsockname()[1]
    async def raw(b):
        r, w = await asyncio.open_connection("127.0.0.1", port); w.write(b); w.write_eof(); d = await r.read(); w.close(); return d
    async def q(m, p, b=None, text=None, key=C.API_KEY):
        t = (text if text is not None else json.dumps(b) if b is not None else "").encode(); d = await raw(b"%s %s HTTP/1.1\r\nHost: ant\r\nX-Key: %s\r\nContent-Length: %d\r\n\r\n" % (m.encode(), p.encode(), key.encode(), len(t)) + t); h, _, c = d.partition(b"\r\n\r\n"); return int(h.split()[1]), json.loads(c)
    async def mode(m, ssid=None):
        for _ in range(400):
            await REAL(.01); i = wifi.info()
            if i["mode"] == m and wifi.pending is None and (ssid is None or i["ssid"] == ssid): return i
        raise AssertionError((m, ssid, wifi.info()))
    task = asyncio.create_task(wifi.run()); i = await mode("access_point"); assert i["ip"] == "192.168.4.1" and len(wifi.ap.cfg["password"]) >= 8
    c, s = await q("GET", "/status"); assert c == 200 and s["obstacle_mm"] == 412 and s["left"]["position_deg"] is None and not s["left"]["ready"]
    assert (await q("POST", "/move", {"left": 30, "right": -20, "time_s": 5}))[0] == 200 and robot.target == [30, -20] and robot.time_left == 5
    robot.update(.1); assert (await q("GET", "/status"))[1]["moving"]; assert (await q("POST", "/stop"))[0] == 200 and robot.now == [0, 0]
    for b in ({}, {"left": 30}, {"left": "a", "right": 1}, {"left": 99, "right": 0}, {"left": 2, "right": 0}, {"left": True, "right": 0}, {"left": 10, "right": 10, "time_s": 0}, {"left": 10, "right": 10, "time_s": 999}): assert (await q("POST", "/move", b))[0] == 400, b
    assert robot.target == [0, 0]
    for k in ("", "zly"): assert [(await q(m, p, b, key=k))[0] for m, p, b in (("GET", "/status", None), ("POST", "/move", {"left": 20, "right": 20}), ("POST", "/wifi", {"ssid": "Dom"}), ("POST", "/stop", None))] == [401, 401, 401, 200]
    assert (await q("POST", "/walk", {"distance_mm": 100}))[0] == 409 and (await q("POST", "/turn", {"angle_deg": 90}))[0] == 409      # polozenie nieznane
    robot.left.ready = robot.right.ready = True
    c, x = await q("POST", "/walk", {"distance_mm": -100}); assert c == 200 and x["task"]["state"] == "running" and robot.target == [-20, -20]
    c, x = await q("POST", "/turn", {"angle_deg": 90, "speed": 15}); assert c == 200 and robot.target == [0, 15]
    c, x = await q("POST", "/turn", {"angle_deg": 90, "back": True}); assert c == 200 and robot.target == [-20, 0]
    await q("POST", "/stop"); assert (await q("GET", "/status"))[1]["task"]["state"] == "stopped"
    for p, b in (("/walk", {}), ("/walk", {"distance_mm": 0}), ("/walk", {"distance_mm": 99999}), ("/walk", {"distance_mm": 100, "speed": 99}), ("/walk", {"distance_mm": 100, "speed": -20}), ("/turn", {"angle_deg": 0}), ("/turn", {"angle_deg": 999}), ("/turn", {"angle_deg": 90, "back": 1})): assert (await q("POST", p, b))[0] == 400, (p, b)
    robot.obstacle = 100; c, x = await q("POST", "/walk", {"distance_mm": 100}); assert c == 409 and x["obstacle_mm"] == 100 and (await q("POST", "/walk", {"distance_mm": -100}))[0] == 200
    robot.obstacle = None; robot.stop(); robot.left.ready = robot.right.ready = False
    for t in ("{", "[1]", '"x"'): assert (await q("POST", "/move", text=t))[0] == 400
    assert (await q("GET", "/nic"))[0] == 404 and (await q("GET", "/move"))[0] == 405
    for b in (b"", b"abc\r\n\r\n", b"GET\r\n\r\n", b"\xff\xfe /x\r\n\r\n", b"POST /move HTTP/1.1\r\nContent-Length: x\r\n\r\n", b"POST /move HTTP/1.1\r\nContent-Length: 50\r\n\r\n{}", b"POST /move HTTP/1.1\r\nContent-Length: 99999\r\n\r\n"): await raw(b)
    for b in ({}, {"ssid": ""}, {"ssid": "x" * 33}, {"ssid": "Dom", "password": "krotkie"}): assert (await q("POST", "/wifi", b))[0] == 400
    robot.move(20, 20); robot.update(.1); assert (await q("POST", "/wifi", {"ssid": "Dom", "password": "haslo-domowe"}))[0] == 202 and robot.now == [0, 0]; await mode("station", "Dom")
    await q("POST", "/wifi", {"ssid": "Telefon", "password": "inne-haslo"}); await mode("station", "Telefon")
    await q("POST", "/wifi", {"ssid": "Dom", "password": "zle-haslo-1"}); await REAL(.05); i = await mode("station", "Telefon"); assert "Dom" in i["last_error"] and i["saved_ssid"] == "Telefon"
    await q("POST", "/wifi", {"ssid": "Otwarta"}); await mode("station", "Otwarta")
    c, i = await q("GET", "/wifi"); assert "password" not in i and "haslo" not in json.dumps(i)
    NETS.clear(); wifi.sta.net = None; await mode("access_point"); NETS["Otwarta"] = None; await mode("station", "Otwarta")
    settings.data.update(ssid=None); settings.load(); assert settings.data["ssid"] == "Otwarta"
    assert not task.done(); task.cancel(); print("API i zmiana sieci: OK")
asyncio.run(main())
