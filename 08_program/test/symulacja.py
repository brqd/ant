"""Model napedu do testow: rozne silniki, wahania obciazenia, impulsy z magnesow. Dziala w Pythonie i MicroPythonie."""
import sys, math, random
sys.path.insert(0, "pico" if len(sys.argv) < 2 else sys.argv[1])
import config as C
from gait import Robot, wrap, K
DT = .01
class Plant:
    """kolo z magnesami; g = sprawnosc, rip = wahanie obciazenia dwa razy na obrot"""
    def __init__(s, th, g, rip): s.th, s.g, s.rip, s.w, s.stuck, s.miss, s.turn = th, g, rip, 0., False, 0, 0.
    def run(s, v, dt):
        w = 0 if abs(v) < C.MOTOR_DEAD_V or s.stuck else (abs(v) - C.MOTOR_DEAD_V) / K * s.g * (1 + s.rip * math.sin(math.radians(2 * s.th + 40))) * (1 if v > 0 else -1)
        s.w += (w - s.w) * min(1, dt / .05); a = s.th; s.th += s.w * dt; s.turn += abs(s.w * dt); hit = False
        for m in (0, 90, 180):
            if math.floor((a - m) / 360) != math.floor((s.th - m) / 360): hit = True
        if hit and s.miss: s.miss -= 1; hit = False
        return hit
class Sim:
    def __init__(s, seed, rip=.12):
        random.seed(seed); u = random.uniform
        s.p = [Plant(u(0, 360), u(.55, .95), u(0, rip)) for _ in "LR"]; s.r = Robot(C.ZERO_LEFT, C.ZERO_RIGHT); s.v = (0, 0); s.home = [None, None]; s.pmax = 0
        s.age = [None, None]
    def go(s, t):
        for _ in range(int(t / DT)):
            dt = DT * random.uniform(.8, 1.4)
            for i, (p, sd) in enumerate(zip(s.p, (s.r.left, s.r.right))):
                hit = p.run(s.v[i], dt)
                if hit: sd.pulse(random.uniform(0, .008))
                if sd.ready and s.home[i] is None: s.home[i] = p.turn
                if sd.ready: s.pmax = max(s.pmax, abs(wrap(sd.a - p.th)))
            s.v = s.r.update(dt); assert max(map(abs, s.v)) <= C.MOTOR_MAX_V + 1e-9
    def err(s): return abs(wrap((s.p[0].th - C.ZERO_LEFT) - (s.p[1].th - C.ZERO_RIGHT) - 180))
def worst(name, val, lim): print("%-52s %7.1f  (granica %s) %s" % (name, val, lim, "OK" if val <= lim else "ZLE")); return val <= lim
