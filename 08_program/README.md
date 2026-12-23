# Program robota ANT (MicroPython, Raspberry Pi Pico W)

Na Pico wgrywa się wszystkie pliki z katalogu `pico/`. Piny i ustawienia napędu są w `pico/config.py`.

## Podłączenie

Wszystkie podłączenia są w `../podłączenia.md`. Dla TB6612 ustawić `DRIVER = "TB6612"` i użyć też GP4, GP8 (PWM lewy, prawy).

## Wgranie

1. Pobrać MicroPython dla **Pico W**: https://micropython.org/download/RPI_PICO_W/ (plik dla zwykłego Pico nie ma WiFi, a plik dla Pico 2 W nie zadziała). Po wymianie na Pico 2 W: https://micropython.org/download/RPI_PICO2_W/, pliki z `pico/` bez zmian.
2. Przytrzymać BOOTSEL, podłączyć USB, skopiować plik `.uf2` na dysk, który się pojawi.
3. W programie Thonny wgrać pliki z `pico/` do głównego katalogu Pico i uruchomić ponownie.

## Pierwsze uruchomienie (robot na podpórce, nogi w powietrzu)

1. Połączyć komputer z siecią `ANT-robot` (hasło w `config.py`, warto zmienić). Adres robota: `192.168.4.1`.
2. `/move` z `left` 15, `right` 0. Jeśli lewa strona idzie do tyłu, ustawić `LEFT_INVERT = True`. Tak samo prawa.
3. Przejść ok. 1,5 obrotu obiema stronami, aż w `/status` będzie `ready: true`.
4. Sprawdzić montaż: gdy otwór w przednim dysku strony jest u góry, znak na jej środkowym kole pośrednim też jest u góry (`position_deg` ok. 0). Kalibracja nie jest potrzebna. Koło założone o jeden ząb inaczej: przełożyć je albo zmienić `ZERO_LEFT` / `ZERO_RIGHT` w `config.py` o 15.
5. Skala silników (stosunek prędkości rzeczywistej do tej bez obciążenia) mierzy się sama w czasie jazdy. Robot zapisuje ją na postoju, gdy zmieni się o ponad 5%, i po włączeniu zaczyna od zapisanej wartości.
6. Na koniec można włączyć `USE_WATCHDOG = True`.

## API

| Polecenie | Treść JSON | Działanie |
|---|---|---|
| `GET /status` | | położenie, prędkość i droga stron, synchronizacja, przeszkoda, błąd |
| `POST /move` | `left`, `right` (mm/s, 0 albo 5–45, minus = do tyłu), `time_s` (domyślnie 2, do 60) | ruch; po tym czasie robot staje, chyba że przyjdzie następne polecenie |
| `POST /walk` | `distance_mm` (±5–2000, minus = do tyłu), `speed` (domyślnie 20 mm/s) | przejście zadanej odległości |
| `POST /turn` | `angle_deg` (±2–360, plus = w lewo), `speed`, `back` (domyślnie `false`) | skręt jedną stroną: zewnętrzna idzie do przodu, a przy `back: true` wewnętrzna do tyłu |
| `POST /stop` | | natychmiastowe zatrzymanie, działa bez klucza |
| `GET /wifi` | | sieć, adres IP, ostatni błąd (bez hasła) |
| `POST /wifi` | `ssid`, `password` | przełączenie na inną sieć |

Przykłady (PowerShell):

```powershell
$ant = "http://192.168.4.1"
$k = @{ "X-Key" = "ant-klucz-8nog" }
Invoke-RestMethod "$ant/status" -Headers $k | ConvertTo-Json
Invoke-RestMethod "$ant/walk" -Headers $k -Method Post -Body '{"distance_mm": 200}'
Invoke-RestMethod "$ant/turn" -Headers $k -Method Post -Body '{"angle_deg": 90}'
Invoke-RestMethod "$ant/move" -Headers $k -Method Post -Body '{"left": 20, "right": 20, "time_s": 5}'
Invoke-RestMethod "$ant/stop" -Method Post
Invoke-RestMethod "$ant/wifi" -Headers $k -Method Post -Body '{"ssid": "NAZWA", "password": "HASLO"}'
```

- `position_deg`: 0–360 w cyklu kroku, 0 = przednia stopa najniżej; `null`, dopóki robot nie zna położenia.
- `error_deg`: odchyłka od przesunięcia stron o 180°.
- `obstacle_mm`: `null`, gdy nic nie widać. Bliżej niż 150 mm robot nie idzie do przodu (`OBSTACLE_STOP_MM`): przerywa ruch, a nowe polecenie do przodu odrzuca (409). Cofanie i skręt z `back: true` działają. `null` może też oznaczać awarię czujnika, a niskich przeszkód czujnik nie widzi.
- `fault`: `left_blocked` albo `right_blocked`, gdy noga się zablokowała. Kasuje go następne polecenie ruchu.
- `task`: ostatnie zadanie: `id`, `type`, `target`, `done` (ile wykonano, dla `/move` zawsze 0) i `state`: `running`, `done`, `obstacle`, `blocked`, `stopped` albo `timeout`. Nowe polecenie ruchu zastępuje poprzednie.

## Sterowanie przez Claude

1. Każde zapytanie oprócz `/stop` musi mieć nagłówek `X-Key` z kluczem `API_KEY` z `config.py`.
2. Najpierw `GET /status`. Gdy `ready` jest `false` (zawsze po włączeniu), wysłać `/move` z `left` 20, `right` 20, `time_s` 8.
3. Wysłać jedno `/walk` albo `/turn`, zapamiętać `task.id` i co ok. 1 s czytać `/status`, aż `state` przestanie być `running`. Dopiero wtedy następne zadanie.
4. `obstacle`: cofnąć się albo skręcić z `back: true`. `blocked` i `timeout`: nie ponawiać, zapytać człowieka.
5. `done` i kąt wynikają z obrotu kół. Prawdziwy skręt będzie mniejszy przez poślizg stóp. Po zmierzeniu go na podłodze poprawić `DEG_PER_TURN`.
6. Skręcać najlepiej o wielokrotność 22,5°. Po innym kącie nogi muszą się na nowo zsynchronizować i na początku `/walk` robot lekko skręci.
7. `/walk` i `/turn` kończą się same, ale po utracie WiFi robot dokończy rozpoczęte zadanie.

## Zmiana sieci

Robot zatrzymuje się i próbuje przez ok. 20 s. Po udanym połączeniu zapisuje sieć i używa jej po włączeniu. Po nieudanym wraca do poprzedniej, a gdy jej nie ma, tworzy `ANT-robot`. Nowy adres: `http://ant.local` albo lista urządzeń w routerze. Pico obsługuje tylko sieci 2,4 GHz.

Klucz jest przesyłany bez szyfrowania, więc chroni przed przypadkowym użyciem, a nie przed podsłuchem w tej samej sieci. Zmienić go w `config.py`. Hasło WiFi jest zapisane na Pico otwartym tekstem w `settings.json`.

## Testy na komputerze

W katalogu `08_program`: `python test/test_chod.py` (symulacja chodu), `python test/test_zadania.py` (`/walk`, `/turn`, przeszkoda) i `python test/test_api.py`.
