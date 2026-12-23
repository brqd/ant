"""Ustawienia zapamietywane na Pico po wylaczeniu (siec, skala silnikow)."""
import json
import os

FILE = "settings.json"
data = {"ssid": None, "password": "", "scale_left": 0.8, "scale_right": 0.8}


def load():
    try:
        with open(FILE) as f:
            data.update(json.load(f))
    except (OSError, ValueError):
        pass


def save(**kw):
    data.update(kw)
    with open(FILE + ".tmp", "w") as f:     # przerwany zapis nie psuje starego pliku
        json.dump(data, f)
    try:
        os.remove(FILE)
    except OSError:
        pass
    os.rename(FILE + ".tmp", FILE)


def keep_scale(robot):
    """zapisuje skale silnikow, gdy robot stoi, a skala zmienila sie o ponad 5 %. Podczas jazdy nie, bo zapis wstrzymuje program"""
    if robot.now != [0.0, 0.0] or robot.target != [0.0, 0.0] or robot.left.coast or robot.right.coast:
        return False
    new = {}
    for name, s in (("scale_left", robot.left), ("scale_right", robot.right)):
        if s.ready and abs(s.scale - data[name]) > 0.05 * data[name]:
            new[name] = round(s.scale, 3)
    if new:
        save(**new)
    return bool(new)
