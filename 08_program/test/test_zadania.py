"""Zadania /walk i /turn, przeszkoda i wyniki na symulowanym napedzie. Droga i kat liczone z rzeczywistego obrotu kol, bez poslizgu stop."""
from symulacja import *
MM = C.MM_PER_TURN / 360
def gotowy(seed):
    s = Sim(seed); s.r.move(20, 20, 60); s.go(12); s.r.stop(); s.go(.5); assert s.r.left.ready and s.r.right.ready; return s
def zadanie(s, limit=400):
    a = [p.th for p in s.p]; t = 0
    while s.r.task["state"] == "running" and t < limit: s.go(.1); t += .1
    s.go(.5); assert s.v == (0., 0.); return [(p.th - b) * MM for p, b in zip(s.p, a)], t
ok = True; Z = []; W = []; A = []; F = []; S = []
for sd in range(30):
    s = gotowy(sd)
    for mm, v in ((200, 20), (-120, 12), (35, 40), (1000, 30)):
        assert s.r.walk(mm, v); d, t = zadanie(s); assert s.r.task["state"] == "done", s.r.task; W.append(abs(sum(d) / 2 - mm)); assert abs(s.r.task["done"] - mm) <= 2
    for deg, back in ((90, False), (-45, False), (22.5, True), (-90, True)):
        a = s.r.sync_error; assert s.r.turn(deg, 20, back); d, t = zadanie(s); assert s.r.task["state"] == "done"
        kat = (d[1] - d[0]) / C.MM_PER_TURN * C.DEG_PER_TURN; A.append(abs(kat - deg)); stoi = (deg > 0) != back; assert abs(d[0 if stoi else 1]) < 2; assert (max(d, key=abs) < 0) == back; F.append(abs(wrap(s.r.sync_error - a)))
    s.r.walk(800, 20); a = [p.th for p in s.p]; s.go(5); s.p[sd % 2].miss = 1; zadanie(s); assert s.r.task["state"] == "done"; Z.append(abs(sum(p.th - q for p, q in zip(s.p, a)) / 2 * MM - 800))      # zgubiony impuls w drodze
    # przeszkoda 400 mm z przodu, odczyt co 0,1 s opozniony o 3 pomiary
    s.r.walk(1000, 45); o = [p.th for p in s.p]; hist = []
    while s.r.task["state"] == "running":
        x = 400 - sum((p.th - q) * MM for p, q in zip(s.p, o)) / 2; hist.append(x); s.r.obstacle = hist[-3] if len(hist) > 2 else None; s.go(.1)
    s.go(.5); assert s.r.task["state"] == "obstacle" and s.v == (0., 0.); S.append(C.OBSTACLE_STOP_MM - x); n = s.r.task["id"]
    assert not s.r.walk(100, 20) and not s.r.turn(45, 20) and not s.r.move(20, 20) and s.r.task["id"] == n
    assert s.r.turn(45, 20, True); zadanie(s); assert s.r.task["state"] == "done"; assert s.r.walk(-50, 20); zadanie(s); assert s.r.task["state"] == "done"
    s.r.obstacle = None; s.r.walk(500, 20); s.go(2); s.r.stop(); assert s.r.task["state"] == "stopped" and 0 < s.r.task["done"] < 100
    s.r.move(20, 20, 2); s.go(2.6); assert s.r.task["state"] == "done"
    s.r.walk(500, 20); s.r.turn(22.5, 20); assert s.r.task["type"] == "turn"; zadanie(s); assert s.r.task["state"] == "done"      # nowe zadanie zastepuje stare
    s.p[0].stuck = True; s.r.walk(500, 20); zadanie(s); assert s.r.task["state"] == "blocked" and s.r.fault == "left_blocked"; s.p[0].stuck = False
ok &= worst("/walk: blad odleglosci [mm]", max(W), 10); ok &= worst("/walk ze zgubionym impulsem: blad odleglosci [mm]", max(Z), 10)
ok &= worst("/turn: blad kata bez poslizgu [st.]", max(A), 3)
ok &= worst("/turn o wielokrotnosc 22,5: zmiana ustawienia nog [st.]", max(F), 40); ok &= worst("przeszkoda: o ile blizej niz prog [mm]", max(S), 30)
print("srednio: odleglosc %.1f mm, kat %.1f st." % (sum(W) / len(W), sum(A) / len(A)))
print("WYNIK", "OK" if ok else "ZLE")
