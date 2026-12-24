"""Ustawienia robota ANT. Siec WiFi ustawia sie poleceniem POST /wifi, nie tutaj."""
# --- piny Pico W, takie same w Pico 2 W (numery GP) ---
DRIVER = "DRV8833"          # albo "TB6612"
LEFT_IN1, LEFT_IN2 = 6, 2      # BIN1, BIN2
RIGHT_IN1, RIGHT_IN2 = 5, 4    # AIN1, AIN2
LEFT_PWM, RIGHT_PWM = 7, 8  # tylko TB6612
DRIVER_ENABLE = 3           # STBY (TB6612) albo SLEEP / EEP (DRV8833)
LEFT_HALL, RIGHT_HALL = 10, 11
SONAR_TRIG, SONAR_ECHO = 14, 15
LEFT_INVERT = False         # True, gdy ta strona idzie do tylu zamiast do przodu
RIGHT_INVERT = False

# --- naped ---
BATTERY_V = 7.4             # dwa ogniwa szeregowo, napiecie srednie
MOTOR_MAX_V = 6.0           # silnik 1:90 Bi-Metal; dla 1:120 z plastikiem: 4.5
MOTOR_DEAD_V = 0.6          # ponizej silnik nie rusza (zalozenie)
DISC_DEG_S = 339.0          # dysk przy MOTOR_MAX_V bez obciazenia: 113 obr./min silnika, przelozenie 2:1 (1:120: 270)
MM_PER_TURN = 69.6          # droga na obrot dysku, otwor r = 8,03
MAX_SPEED = 45              # mm/s
MIN_SPEED = 5               # mm/s, wolniej nie warto
ACCEL = 60                  # mm/s na sekunde

ZERO_LEFT = 187.5           # kat kola z magnesami, gdy przednia stopa strony jest najnizej; wynika z montazu wedlug znaku
ZERO_RIGHT = 352.5          # na srodkowym kole posrednim. Kolo zalozone o 1 zab dalej = 15 st. roznicy

# --- synchronizacja i zabezpieczenia ---
SYNC_GAIN = 0.6             # stopnie/s poprawki na stopien bledu
SYNC_MAX = 0.25             # najwieksza poprawka jako czesc predkosci
MOVE_TIME = 2.0             # s, tyle robot idzie po jednym poleceniu /move
MOVE_TIME_MAX = 60.0
DEG_PER_TURN = 22.5         # skret robota na obrot dysku jedna strona, teoretycznie; poprawic po pomiarze na podlodze
WALK_MAX = 2000             # mm w jednym poleceniu /walk
TURN_MAX = 360              # stopnie w jednym poleceniu /turn
TASK_SPEED = 20             # mm/s, domyslna predkosc /walk i /turn
OBSTACLE_STOP_MM = 150      # od czujnika; blizej robot nie idzie do przodu; 0 = wylaczone
STALL_DEG = 450             # zadany obrot bez impulsu, po ktorym strona uznana jest za zablokowana
USE_WATCHDOG = False        # True po uruchomieniu: zawieszony program zrestartuje Pico

# --- dostep ---
API_KEY = "ant-klucz-8nog"  # wysylany w naglowku X-Key, warto zmienic; "" = bez klucza. /stop dziala zawsze bez klucza

# --- wlasna siec robota, gdy nie ma zapisanej ---
AP_SSID = "ANT-robot"
AP_PASSWORD = "ant-robot-8nog"   # co najmniej 8 znakow, warto zmienic
HOSTNAME = "ant"
COUNTRY = "PL"
