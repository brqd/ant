"""Symulacja: prawdziwe obciazenie, rozne silniki, impulsy z magnesow. Dziala w Pythonie i MicroPythonie."""
from symulacja import *
N = 60; ok = True; H = []; E1 = []; E2 = []; E3 = []; P = []; T = []; V = []
for sd in range(N):
    s = Sim(sd); v = (12, 20, 30)[sd % 3] * (1 if sd % 2 else -1); s.r.move(v, v, 60); s.go(40); H += s.home; E1.append(s.err()); P.append(s.pmax); assert s.home[0] and s.home[1]
    a = [p.turn for p in s.p]; s.go(15)
    if abs(v) < 30: V += [abs((p.turn - b) / 15 * C.MM_PER_TURN / 360 / abs(v) - 1) * 100 for p, b in zip(s.p, a)]
    s.r.move(15, 25, 60); s.go(10); s.r.move(-15, 15, 60); s.go(8); s.r.move(20, 20, 60); s.go(25); E2.append(s.err())
    s.p[0].miss = 1; s.go(20); E3.append(s.err()); assert s.r.fault is None, (sd, s.r.fault)
    s.p[1].stuck = True; s.r.move(20, 20, 60); t = 0
    while s.r.fault is None and t < 30: s.go(.1); t += .1
    assert s.r.fault == "right_blocked" and s.v == (0., 0.), (sd, s.r.fault); T.append(t)
    s.p[1].stuck = False; s.r.move(20, 20); s.go(1); assert s.r.fault is None and s.v[0] > 0; s.go(1.6); assert s.v == (0., 0.), "brak zatrzymania po 2 s"
ok &= worst("obrot do poznania polozenia [st.]", max(H), 560); ok &= worst("blad polozenia po rozpoznaniu [st.]", max(P), 45)
ok &= worst("blad synchronizacji, jazda prosto [st.]", max(E1), 15); ok &= worst("blad synchronizacji po skretach i zawracaniu [st.]", max(E2), 15)
ok &= worst("blad synchronizacji po zgubionym impulsie [st.]", max(E3), 15); ok &= worst("blad predkosci przy 12 i 20 mm/s [%]", max(V), 10); ok &= worst("wykrycie zablokowanej nogi [s]", max(T), 6)
print("WYNIK", "OK" if ok else "ZLE")
