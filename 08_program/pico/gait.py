"""Polozenie, predkosc i synchronizacja stron. Bez sprzetu, wiec dziala tez na komputerze.

Kolo z magnesami robi jeden obrot na cykl kroku. Magnesy: 0, 90, 180 st., miejsce 270 jest puste.
Kat rosnie przy jezdzie do przodu. Miedzy magnesami polozenie jest szacowane z napiecia silnika,
a kazdy impuls poprawia polozenie i skale tego szacunku.
"""
import config as C

K = (C.MOTOR_MAX_V - C.MOTOR_DEAD_V) / C.DISC_DEG_S


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def wrap(a):
    """kat w zakresie -180..180"""
    return (a + 180) % 360 - 180


def following(m, d):
    """nastepny magnes w kierunku d"""
    return (m + 90) % 270 if d > 0 else (m - 90) % 270


class Side:
    def __init__(self, zero=0.0, scale=0.8):
        self.zero = zero        # kat kola, przy ktorym przednia stopa jest najnizej
        self.a = 0.0            # kat kola z magnesami
        self.total = 0.0        # laczny obrot w stopniach (droga)
        self.speed = 0.0        # stopnie/s ze znakiem
        self.ready = False
        self.scale = clamp(scale, 0.15, 1.5)    # rzeczywista predkosc / predkosc bez obciazenia
        self.d = 1
        self.last, self.next = 0, 90
        self.hist = []          # trzy ostatnie odstepy miedzy impulsami
        self.valid = False      # odstep liczony od impulsu, a nie od startu
        self.travel = 0.0       # obrot bez obciazenia od ostatniego impulsu
        self.demand = 0.0       # zadany obrot od ostatniego impulsu
        self.model = 0.0
        self.coast = 0.0        # przez tyle sekund po zatrzymaniu kolo moze jeszcze dobiegac

    @property
    def position(self):
        return (self.a - self.zero) % 360

    def restart(self):
        self.demand = 0.0

    def step(self, dt, w):
        """w: zadana predkosc w stopniach/s. Zwraca napiecie silnika ze znakiem."""
        if w == 0:
            self.speed = self.model = 0.0
            self.coast = max(0.0, self.coast - dt)
            return 0.0
        self.coast = 0.3
        d = 1 if w > 0 else -1
        if d != self.d:         # zmiana kierunku: wracamy do ostatniego magnesu
            self.d = d
            self.last, self.next = self.next, self.last
            self.hist = []
            self.valid = False
            self.travel = self.demand = 0.0
        gap = (self.next - self.last) * d % 360 if self.ready else 180
        s = self.scale
        if self.travel * s > gap * 1.1:     # impuls sie spoznia: noga idzie wolniej, trzeba mocniej
            s = max(0.15, gap * 1.1 / self.travel)
        v = min(C.MOTOR_MAX_V, C.MOTOR_DEAD_V + K * abs(w) / s)
        self.model = (v - C.MOTOR_DEAD_V) / K
        self.travel += self.model * dt
        self.demand += abs(w) * dt
        self.speed = d * self.model * s
        self._advance(self.model * s * dt)
        return d * v

    def _advance(self, move):
        if self.ready:          # bez impulsu nie da sie minac nastepnego magnesu
            left = (self.next - self.a) * self.d % 360
            if left > 200:
                left = 0.0
            move = min(move, left)
        self.a = (self.a + self.d * move) % 360
        self.total += self.d * move

    def pulse(self, age=0.0):
        """impuls czujnika Halla sprzed age sekund"""
        if not self.model and self.coast <= 0:     # impuls na postoju nic nie mowi
            return
        extra = self.model * age
        seen = max(0.0, self.travel - extra)
        found = None
        if self.valid and seen > 0:
            if self.ready:
                gap = (self.next - self.last) * self.d % 360
                self.scale = clamp(self.scale + 0.4 * (gap / seen - self.scale), 0.15, 1.5)
            self.hist = (self.hist + [seen])[-3:]
            found = self._pattern()
        magnet = self.next
        if found is not None:
            magnet = found
            if not self.ready:
                self.scale = clamp(360 / sum(self.hist), 0.15, 1.5)
                self.a = float(magnet)
                self.ready = True
        if self.ready:
            miss = (magnet - self.a) * self.d % 360      # zgubiony impuls opoznia rachunek, wiec poprawka zwykle do przodu
            self.total += self.d * (miss - 360 if miss > 270 else miss)
            self.a = float(magnet)
            self.last, self.next = magnet, following(magnet, self.d)
        self.valid = True
        self.travel = extra
        self.demand = 0.0
        self._advance(extra * self.scale)

    def _pattern(self):
        """dwa razy dluzszy odstep = puste miejsce; zwraca kat magnesu, ktory wlasnie minal"""
        h = self.hist
        if len(h) < 3:
            return None
        i = h.index(max(h))
        if h[i] < 1.4 * max(h[j] for j in range(3) if j != i):
            return None
        m = 0 if self.d > 0 else 180
        for _ in range(2 - i):
            m = following(m, self.d)
        return m


class Robot:
    def __init__(self, zero_left=0.0, zero_right=0.0, scale_left=0.8, scale_right=0.8):
        self.left, self.right = Side(zero_left, scale_left), Side(zero_right, scale_right)
        self.target = [0.0, 0.0]    # mm/s
        self.now = [0.0, 0.0]       # po lagodnym rozpedzaniu
        self.time_left = 0.0
        self.fault = None
        self.sync_active = False
        self._sign = 1
        self.limit = 1.0            # wspolne zwolnienie, gdy slabsza strona nie nadaza
        self.obstacle = None        # mm, z czujnika odleglosci
        self.task = None            # ostatnie zadanie i jego wynik
        self._goal = None           # (strony, mm na strone, polozenia na starcie, predkosci)
        self._id = 0

    def _new(self, kind, target, left, right, time_s):
        """nowe zadanie; False = za blisko przeszkoda"""
        if self._near(left, right):
            return False
        self._goal = None
        self._start(left, right, time_s)
        self._id += 1
        self.task = {"id": self._id, "type": kind, "state": "running", "target": target, "done": 0}
        return True

    def _near(self, left, right):
        """przeszkoda blisko, a robot jako calosc idzie do przodu"""
        return left + right > 0 and self.obstacle is not None and self.obstacle < C.OBSTACLE_STOP_MM

    def _finish(self, state):
        if self.task and self.task["state"] == "running":
            self._progress()
            self.task["state"] = state
        self._goal = None

    def _progress(self):
        """wykonana czesc zadania w mm na strone; zapisuje ja tez w task w jednostkach zadania"""
        if not self._goal:
            return 0.0
        sides, mm, start, _ = self._goal
        done = sum(abs(s.total - a) for s, a in zip(sides, start)) / len(sides) * C.MM_PER_TURN / 360
        self.task["done"] = round(self.task["target"] * done / mm)
        return done

    def move(self, left, right, time_s=C.MOVE_TIME):
        """predkosci stron przez zadany czas"""
        return self._new("move", time_s, left, right, time_s)

    def walk(self, mm, speed):
        """prosto na odleglosc mm, minus = do tylu"""
        v = speed if mm > 0 else -speed
        return self._task("walk", mm, abs(mm), v, v)

    def turn(self, deg, speed, back=False):
        """skret jedna strona; plus = w lewo (prawa strona do przodu), back = druga strona do tylu"""
        v = -speed if back else speed
        left = (deg > 0) == back
        return self._task("turn", deg, abs(deg) / C.DEG_PER_TURN * C.MM_PER_TURN, v if left else 0, 0 if left else v)

    def _task(self, kind, target, mm, left, right):
        v = max(abs(left), abs(right))
        if not self._new(kind, target, left, right, mm / v * 2.5 + 5):      # czas tylko na wypadek klopotow
            return False
        sides = [s for s, x in ((self.left, left), (self.right, right)) if x]
        self._goal = (sides, mm, [s.total for s in sides], (left, right))
        return True

    def _steer(self):
        """zwalnia przed celem i konczy zadanie"""
        _, mm, _, v = self._goal
        rest = mm - self._progress()
        if rest <= 0:
            self.stop("done")
            return
        top = max(C.MIN_SPEED, (2 * C.ACCEL * rest) ** 0.5)
        self.target = [clamp(x, -top, top) for x in v]

    def _start(self, left, right, time_s):
        if self.fault or self.now == [0.0, 0.0]:
            self.left.restart()
            self.right.restart()
        self.fault = None
        self.target = [float(left), float(right)]
        self.time_left = time_s

    def stop(self, state="stopped"):
        self._finish(state)
        self.target = [0.0, 0.0]
        self.now = [0.0, 0.0]
        self.time_left = 0.0

    @property
    def sync_error(self):
        """0 = strony przesuniete dokladnie o pol kroku; plus = lewa za bardzo z przodu"""
        if not (self.left.ready and self.right.ready):
            return None
        return wrap(self.left.position - self.right.position - 180)

    def update(self, dt):
        """zwraca napiecia (lewy, prawy)"""
        if self._near(self.now[0], self.now[1]):
            self.stop("obstacle")
        if self._goal:
            self._steer()
        if self.time_left > 0:
            self.time_left -= dt
            if self.time_left <= 0:
                self._finish("timeout" if self._goal else "done")
                self.target = [0.0, 0.0]
        for i in (0, 1):
            step = C.ACCEL * dt
            self.now[i] += clamp(self.target[i] - self.now[i], -step, step)
        w = [v * 360 / C.MM_PER_TURN * self.limit for v in self.now]
        e = self.sync_error
        self.sync_active = e is not None and w[0] == w[1] and w[0] != 0
        if self.sync_active:
            if abs(e) < 170:            # przy ok. 180 st. trzymaj sie jednego kierunku poprawki
                self._sign = 1 if e > 0 else -1
            lim = C.SYNC_MAX * abs(w[0])
            c = clamp(self._sign * abs(e) * C.SYNC_GAIN, -lim, lim)
            w = [w[0] - c, w[1] + c]
        out = (self.left.step(dt, w[0]), self.right.step(dt, w[1]))
        full = max(abs(out[0]), abs(out[1])) >= C.MOTOR_MAX_V
        self.limit = clamp(self.limit + (-0.15 if full else 0.05) * dt, 0.4, 1.0)
        for name, s in (("left", self.left), ("right", self.right)):
            if s.demand > C.STALL_DEG:
                self.stop("blocked")
                self.fault = name + "_blocked"
                self.left.step(dt, 0)
                self.right.step(dt, 0)
                return (0.0, 0.0)
        return out
