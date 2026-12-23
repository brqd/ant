"""Silniki, czujniki Halla i HC-SR04."""
import time
import rp2
from machine import Pin, PWM
import config as C


class Motor:
    def __init__(self, in1, in2, pwm, invert):
        self.invert = invert
        self.tb = C.DRIVER == "TB6612"
        if self.tb:
            self.a, self.b = Pin(in1, Pin.OUT, value=0), Pin(in2, Pin.OUT, value=0)
            self.p = PWM(Pin(pwm), freq=20000, duty_u16=0)
        else:
            self.a = PWM(Pin(in1), freq=20000, duty_u16=0)
            self.b = PWM(Pin(in2), freq=20000, duty_u16=0)

    def volts(self, v):
        if self.invert:
            v = -v
        duty = int(65535 * min(1, min(abs(v), C.MOTOR_MAX_V) / C.BATTERY_V))
        if self.tb:
            self.a.value(v > 0)
            self.b.value(v < 0)
            self.p.duty_u16(duty)
        elif v == 0:
            self.a.duty_u16(0)
            self.b.duty_u16(0)
        else:                   # drugie wejscie stale wlaczone: rowniejsza praca przy malej predkosci
            on, pwm = (self.a, self.b) if v > 0 else (self.b, self.a)
            on.duty_u16(65535)
            pwm.duty_u16(65535 - duty)


class Hall:
    """zapamietuje chwile ostatniego impulsu (magnes nadchodzi = stan niski)"""
    def __init__(self, pin):
        self.t = time.ticks_us()
        self.new = False
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.pin.irq(self._irq, Pin.IRQ_FALLING)

    def _irq(self, _):
        t = time.ticks_us()
        if time.ticks_diff(t, self.t) > 50000:
            self.t = t
            self.new = True

    def take(self):
        """wiek impulsu w sekundach albo None"""
        if not self.new:
            return None
        self.new = False
        return max(0, time.ticks_diff(time.ticks_us(), self.t)) / 1e6


@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def _echo():
    pull(block)                 # najwieksza liczba krokow
    mov(x, osr)
    set(pins, 1)[11]            # 12 us impulsu Trig
    set(pins, 0)
    wait(1, pin, 0)
    label("loop")
    jmp(x_dec, "high")
    jmp("end")
    label("high")
    jmp(pin, "loop")            # jeden obieg = 2 us
    label("end")
    mov(isr, x)
    push(noblock)


class Sonar:
    STEPS = 14000               # 28 ms, ok. 4,8 m

    def __init__(self):
        self.echo = Pin(C.SONAR_ECHO, Pin.IN)
        self.sm = rp2.StateMachine(0, _echo, freq=1000000, set_base=Pin(C.SONAR_TRIG), in_base=self.echo, jmp_pin=self.echo)
        self.sm.active(1)
        self.last = []
        self.busy = False

    def poll(self):
        """wywolywac co ok. 100 ms: odbiera poprzedni pomiar i zaczyna nastepny"""
        if self.busy:
            mm = None
            if self.sm.rx_fifo():
                n = self.sm.get()
                if n < self.STEPS:
                    mm = (self.STEPS - n) * 2 * 0.1715
            else:               # brak odpowiedzi czujnika
                self.sm.active(0)
                self.sm.restart()
                self.sm.active(1)
            self.last = (self.last + [mm if mm and 20 <= mm <= 4000 else None])[-3:]
        self.busy = not self.echo.value()
        if self.busy:
            self.sm.put(self.STEPS)
        else:
            self.last = (self.last + [None])[-3:]

    @property
    def mm(self):
        """srodkowy z trzech pomiarow; None = nic nie widac albo brak czujnika"""
        v = sorted(x for x in self.last if x is not None)
        return round(v[len(v) // 2]) if len(v) >= 2 else None
