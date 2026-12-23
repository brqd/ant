"""Robot ANT: start programu."""
import asyncio
import time
from machine import Pin, WDT
import config as C
import settings
from api import Api
from gait import Robot
from hardware import Hall, Motor, Sonar
from wifi import Wifi

settings.load()
enable = Pin(C.DRIVER_ENABLE, Pin.OUT, value=0)
motors = (Motor(C.LEFT_IN1, C.LEFT_IN2, C.LEFT_PWM, C.LEFT_INVERT), Motor(C.RIGHT_IN1, C.RIGHT_IN2, C.RIGHT_PWM, C.RIGHT_INVERT))
halls = (Hall(C.LEFT_HALL), Hall(C.RIGHT_HALL))
sonar = Sonar()
robot = Robot(C.ZERO_LEFT, C.ZERO_RIGHT, settings.data["scale_left"], settings.data["scale_right"])
wifi = Wifi()
led = Pin("LED", Pin.OUT)


async def drive():
    """petla sterowania, 100 razy na sekunde"""
    wdt = WDT(timeout=8000) if C.USE_WATCHDOG else None
    enable.value(1)
    t = time.ticks_us()
    while True:
        await asyncio.sleep_ms(10)
        now = time.ticks_us()
        dt, t = time.ticks_diff(now, t) / 1e6, now
        for h, s in zip(halls, (robot.left, robot.right)):
            age = h.take()
            if age is not None:
                s.pulse(age)
        for m, v in zip(motors, robot.update(dt)):
            m.volts(v)
        if wdt:
            wdt.feed()


async def slow():
    """czujnik odleglosci, zapis skali silnikow i dioda: swieci = w sieci, mruga = wlasna siec albo laczenie"""
    n = 0
    while True:
        sonar.poll()
        robot.obstacle = sonar.mm
        n += 1
        led.value(1 if wifi.mode == "station" else n // 5 % 2)
        try:
            settings.keep_scale(robot)
        except OSError:         # pelna pamiec nie moze zatrzymac robota
            pass
        await asyncio.sleep_ms(100)


async def main():
    tasks = [asyncio.create_task(x) for x in (drive(), slow(), wifi.run())]
    api = Api(robot, sonar, wifi)
    await asyncio.start_server(api.client, "0.0.0.0", 80)
    await asyncio.gather(*tasks)        # blad w dowolnym zadaniu konczy program i wylacza silniki


try:
    asyncio.run(main())
finally:
    enable.value(0)
    for m in motors:
        m.volts(0)
