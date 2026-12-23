"""Zapamietywanie skali silnikow. Dziala w Pythonie i MicroPythonie."""
from symulacja import *
import os, settings
settings.FILE = "test_skala.json"
start = dict(settings.data)
def usun():
    for f in (settings.FILE, settings.FILE + ".tmp"):
        try: os.remove(f)
        except OSError: pass
try:
    n = [0]; org = settings.save
    def licz(**k): n[0] += 1; org(**k)
    settings.save = licz; bez = []; z = []
    for seed in range(40):
        settings.data.update(start); s = Sim(seed, 0); assert not settings.keep_scale(s.r)      # nic nie zmierzono
        s.r.move(20, 20, 9); s.go(4); s.r.left.scale = 1.2; assert not settings.keep_scale(s.r)          # w ruchu nie zapisuje
        s.go(12); s.r.move(20, 20, 6); s.go(8); settings.keep_scale(s.r); k = n[0]; assert not settings.keep_scale(s.r) and n[0] == k      # drugi raz bez zmian
        zap = dict(settings.data); settings.data.update(start)
        if zap["scale_left"] != start["scale_left"] or zap["scale_right"] != start["scale_right"]: settings.load(); assert settings.data["scale_left"] == zap["scale_left"] and settings.data["scale_right"] == zap["scale_right"]
        for i, p in enumerate(s.p):         # ponowne wlaczenie: blad predkosci, zanim robot pozna polozenie
            q = zap[("scale_left", "scale_right")[i]]; bez.append(abs(p.g / .8 - 1) * 100); z.append(abs(p.g / q - 1) * 100)
        r = Robot(C.ZERO_LEFT, C.ZERO_RIGHT, zap["scale_left"], zap["scale_right"]); assert (r.left.scale, r.right.scale) == (zap["scale_left"], zap["scale_right"]) and not r.left.ready
    assert Robot(0, 0, 99, -1).left.scale == 1.5        # bledny plik nie rozpedzi silnika
    print("predkosc tuz po wlaczeniu, najwiekszy blad bez zapisu: %.0f %%" % max(bez))
    ok = worst("predkosc tuz po wlaczeniu z zapisana skala, blad [%]", max(z), 10) and n[0] > 20
    print("WYNIK", "OK" if ok else "ZLE")
finally:
    usun()
