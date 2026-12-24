# ANT: lista części

## Do wydrukowania

| Plik STL | Sztuk | Uwagi |
|---|---|---|
| `04_model_nogi/stl/szpikulec.stl` | 8 |  |
| `04_model_nogi/stl/belka_dolna_z_trzpieniem.stl` | 8 | podpora tylko pod trzpieniem |
| `04_model_nogi/stl/belka_gorna.stl` | 8 |  |
| `04_model_nogi/stl/zwrotnica.stl` | 8 |  |
| `04_model_nogi/stl/sworzen_poziomy.stl` | 32 |  |
| `04_model_nogi/stl/zatyczka.stl` | 32 | warto kilka zapasowych |
| `04_model_nogi/stl/sworzen_pionowy.stl` | 38 | 16 w nogach, 22 jako łączniki kadłuba; z zatrzaskiem, pełne wypełnienie, kilka zapasowych; ten sam plik jest też w katalogu 06 |
| `06_model_platformy/stl/scianka.stl` | 2 | płaską stroną do stołu |
| `06_model_platformy/stl/poklad.stl` | 1 | druk na krawędzi, z obrzeżem (brim) |
| `06_model_platformy/stl/taca.stl` | 1 | druk na krawędzi, z obrzeżem (brim) |
| `06_model_platformy/stl/przod_czujnika.stl` | 1 |  |
| `06_model_platformy/stl/rozporka.stl` | 2 |  |
| `06_model_platformy/stl/dysk.stl` | 8 | jeden otwór trzpienia r = 8,03; min. 4 obrysy |
| `06_model_platformy/stl/kolo_posrednie.stl` | 6 | magnesy tylko w 2 sztukach, środkowych; te ustawić według znaku (szkic platformy z boku); min. 4 obrysy |
| `06_model_platformy/stl/zebnik.stl` | 2 | **nie drukować**, czeka na pomiar osi silnika |
| `06_model_platformy/stl/os_kola.stl` | 14 | dyski i koła pośrednie; druk na leżąco, pełne wypełnienie, kilka zapasowych |
| **Razem** | **171** | |

Te same części w formacie STEP: `09_step_do_druku/` (liczba sztuk w nazwie pliku).

Gotowe projekty dla Anycubic Slicer Next: `10_druk_3mf/`, z ustawieniami dla każdej części i kilkoma zapasowymi drobnymi częściami, bez zębnika.

| Projekt | Stół 1 | Stół 2 | Stół 3 |
|---|---|---|---|
| `1_proba.3mf` | rozpórka i 4 sworznie pionowe (próba zatrzasku) | jedna noga, dysk, koło pośrednie, osie | |
| `2_nogi.3mf` | 8 szpikulców | belki i zwrotnice | sworznie i zatyczki |
| `3_kadlub.3mf` | 2 ścianki | pokład, taca, płytka czujnika, rozpórki | dyski, koła pośrednie, osie |

Najpierw wydrukować próbnie jedną nogę oraz dysk, koło pośrednie, dwie osie, rozpórkę i kilka sworzni pionowych (próba zatrzasku), żeby sprawdzić luzy.

## Do kupienia

| Element | Sztuk | Uwagi |
|---|---|---|
| Silnik TT 1:90 Bi-Metal, jeden wał (np. Adafruit 3801) | 2 | jeden na stronę, dwa jednakowe |
| Śruba M3 × 25 z nakrętką | 4 | mocowanie silników; łeb najwyżej Ø5,5 × 3 |
| Śrubka do osi silnika, ok. Ø2,5 | 2 | sprawdzić otwór w czole osi |
| Wkręt M2 do tworzywa, łeb najwyżej Ø3,5 | 8–10 | 4 do Pico, 2 do sterownika, 2–4 do HC-SR04; długość ok. 6 |
| Raspberry Pi Pico W (RP2040) | 1 | Pico 2 W pasuje bez zmian w projekcie |
| Sterownik silników Adafruit 3297 (DRV8833) | 1 | przewody lutować wprost do płytki, bez złączki śrubowej |
| Przetwornica Pololu D24V10F5 (5 V, 1 A) | 1 | nie F6 (6 V); przewody lutować bez listwy pinów, wkleić klejem na gorąco |
| Ogniwo 18650 i pojedynczy koszyczek | 2 + 2 | koszyczek do 77 × 21 × 19,5 |
| Wyłącznik przyciskowy, otwór Ø12, ramka 15,5 × 15,5 | 1 | **z podtrzymaniem** (bistabilny), min. 3 A przy ok. 8 V DC; z przodu pod czujnikiem |
| HC-SR04 | 1 | na wyjściu Echo dzielnik 1 kΩ / 2 kΩ |
| Czujnik Halla A3144 | 2 | zasilanie 5 V, opornik 10 kΩ z wyjścia do **3,3 V** (nie do 5 V) |
| Magnes Ø4 × 2 | 6 | po 3 w środkowym kole pośrednim każdej strony |
| Opaski kablowe do 3,5 mm szerokości | 2 | koszyczki |
| Oporniki 10 kΩ, 1 kΩ, 2 kΩ | 2 + 1 + 1 | Halle i dzielnik Echo |
| Dioda Schottky'ego, min. 1 A (np. 1N5819) | 1 | między przetwornicą a VSYS |
| Bezpiecznik szklany 5 × 20, 3 A zwłoczny (T3A) | 1 | przy plusie ogniw |
| Oprawka bezpiecznika 5 × 20 do obudowy, otwór 11,5, długość 38 | 1 | z przodu, przez tacę i pokład |
| Kondensator ceramiczny 100 nF | 2 | na zaciskach silników, zalecany |
