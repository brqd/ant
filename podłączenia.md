# ANT: podłączenia

Piny zgodne z `08_program/pico/config.py`. Zmiana pinu wymaga zmiany w obu miejscach.

![Schemat ideowy](schemat_polaczen.png)

Ułożenie na pokładzie: [uklad_tasm.png](uklad_tasm.png). Oporniki: 2 × 10 kΩ nad płytką Pico, 2 kΩ między nóżkami 20 i 18, 1 kΩ w żyle Echo; wszystkie w koszulce termokurczliwej.

## Schemat zasilania

```
ogniwo 1 (+) ── bezpiecznik 3 A ── wyłącznik ──┬── VMotor + sterownik DRV8833
ogniwo 1 (−) ── ogniwo 2 (+)                   └── VIN  przetwornica D24V10F5
ogniwo 2 (−) ── MASA                                    │
                                                        VOUT 5 V ──┬── dioda ──► VSYS Pico
                                                                   ├── VCC  HC-SR04
                                                                   └── VCC  2 × Hall A3144
MASA wspólna: ogniwa, sterownik, przetwornica, Pico, HC-SR04, Halle
```

## Piny Raspberry Pi Pico W

Pico 2 W ma te same piny i wymiary.

Numer nóżki: licząc od złącza USB, 1–20 po lewej, 40–21 po prawej (USB u góry, widok od strony elementów).

| GP | Nóżka | Kierunek | Dokąd |
|---|---|---|---|
| GP2 | 4 | wyjście | sterownik BIN2 (silnik lewy) |
| GP3 | 5 | wyjście | sterownik SLP (włączanie) |
| GP4 | 6 | wyjście | sterownik AIN2 (silnik prawy) |
| GP5 | 7 | wyjście | sterownik AIN1 (silnik prawy) |
| GP6 | 9 | wyjście | sterownik BIN1 (silnik lewy) |
| GP10 | 14 | wejście | Hall lewy, OUT |
| GP11 | 15 | wejście | Hall prawy, OUT |
| GP14 | 19 | wyjście | HC-SR04 Trig |
| GP15 | 20 | wejście | HC-SR04 Echo **przez dzielnik** |
| 3V3 OUT | 36 | zasilanie | tylko oporniki 10 kΩ czujników Halla |
| GND | 38 | masa | wspólna masa |
| VSYS | 39 | zasilanie | 5 V z przetwornicy przez diodę |

Pozostałe masy na Pico to nóżki 3, 8, 13, 18, 23, 28. Wszystkie sygnały są po jednej stronie płytki.

**Wolne:** GP0, GP1, GP7, GP8, GP9, GP12, GP13, GP16–GP22, GP26–GP28. Propozycja na później: GP26 do pomiaru napięcia ogniw (przez dzielnik, wymaga dopisania w programie), GP0 i GP1 jako port szeregowy.

## Sterownik silników Adafruit 3297 (DRV8833)

| Pole | Dokąd |
|---|---|
| VMotor + | plus ogniw za bezpiecznikiem i wyłącznikiem |
| VMotor − | masa |
| AIN1, AIN2 | GP5, GP4 |
| BIN1, BIN2 | GP6, GP2 |
| SLP | GP3 |
| AOUT1, AOUT2 | silnik prawy (z przodu) |
| BOUT1, BOUT2 | silnik lewy (z tyłu) |
| VM, GND (w rzędzie wejść), FLT, AS, BS | niepodłączone |

Zasilanie podłączać do pól VMotor, nie do VM w rzędzie wejść: tylko VMotor ma zabezpieczenie przed odwrotną biegunowością. Płytka leży tak, że rząd wejść jest po prawej stronie robota, wyjścia silników po lewej, a pola VMotor od strony Pico.

Kierunek silników sprawdzić przy pierwszym uruchomieniu. Gdy strona idzie do tyłu, zamienić jej dwa przewody albo ustawić `LEFT_INVERT` / `RIGHT_INVERT` w `config.py` (jedno z dwóch).

## Przetwornica Pololu D24V10F5

| Pole | Dokąd |
|---|---|
| VIN | plus ogniw za bezpiecznikiem i wyłącznikiem |
| GND | masa |
| VOUT (5 V) | przez diodę do VSYS; bezpośrednio do HC-SR04 i Halli |
| SHDN, PG | niepodłączone |

Opis pól jest od spodu płytki. W robocie leży elementami do góry, polami do Pico; od lewej strony robota do prawej: PG, SHDN, VIN, GND, VOUT. VOUT to jedno pole na cztery żyły (Pico, HC-SR04, dwa Halle): przylutować jeden krótki przewód i rozgałęzić go obok płytki, złącze w koszulce termokurczliwej.

Dioda Schottky'ego (np. 1N5819): **pasek od strony VSYS**. Dzięki niej USB można podłączyć także przy włączonych ogniwach.

## Czujniki Halla A3144 (2 szt.)

Ułożenie taśm: [uklad_tasm.png](uklad_tasm.png), część 2.

Nóżki, patrząc na stronę z napisem, nóżkami w dół:

| Nóżka | Dokąd |
|---|---|
| 1 (lewa) VCC | 5 V |
| 2 (środkowa) GND | masa |
| 3 (prawa) OUT | GP10 (lewy) albo GP11 (prawy) |

Między OUT a **3,3 V** (nóżka 36) opornik 10 kΩ, po jednym na czujnik. Nigdy do 5 V, bo uszkodzi Pico. Strona z napisem w kierunku koła. Biegun magnesu sprawdzić przed wklejeniem: przy właściwym OUT spada do ok. 0 V.

## Czujnik odległości HC-SR04

| Pin | Dokąd |
|---|---|
| VCC | 5 V |
| Trig | GP14 |
| Echo | przez dzielnik do GP15 |
| GND | masa |

```
Echo ── 1 kΩ ──┬── GP15
               └── 2 kΩ ── MASA
```

## Wyłącznik

Przycisk z podtrzymaniem (bistabilny), z przodu pod czujnikiem odległości. Dwie końcówki: jedna do bezpiecznika, druga do VM sterownika i VIN przetwornicy. Końcówki zaizolować koszulką termokurczliwą.

## Przewody

- Ogniwa, bezpiecznik, wyłącznik, VM i masa sterownika: ok. 0,5 mm². Silniki: 0,25 mm² lub więcej. Sygnały: cienkie.
- Masę sterownika i masę przetwornicy prowadzić osobno do minusa ogniw, żeby prąd silników nie płynął przez masę Pico.
- Na zaciski każdego silnika warto dolutować kondensator ceramiczny 100 nF (mniej zakłóceń).

## Długości przewodów

Policzone z modelu 3D przez `dlugosci_kabli.py`: droga po kątach prostych przez otwory w pokładzie i tacy, plus 30 mm zapasu, w górę do 10 mm. Długość dotyczy jednego przewodu.

**zasilanie, 0,5 mm²**

| Od | Do | Sztuk | Długość [mm] |
|---|---|---|---|
| ogniwo 1 (+), przedni koszyk | bezpiecznik | 1 | 110 |
| bezpiecznik | wyłącznik | 1 | 80 |
| ogniwo 1 (−) | ogniwo 2 (+), tylny koszyk | 1 | 40 |
| wyłącznik | sterownik VMotor + | 1 | 190 |
| wyłącznik | przetwornica VIN | 1 | 200 |
| ogniwo 2 (−) | sterownik VMotor − | 1 | 170 |
| ogniwo 2 (−) | przetwornica GND | 1 | 150 |

Razem: 0,9 m.

**silniki, 0,25 mm² (po 2 przewody, skręcone)**

| Od | Do | Sztuk | Długość [mm] |
|---|---|---|---|
| sterownik BOUT1, BOUT2 | silnik lewy (z tyłu) | 2 | 210 |
| sterownik AOUT1, AOUT2 | silnik prawy (z przodu) | 2 | 180 |

Razem: 0,8 m.

**5 V, 3,3 V i masa czujników, 0,14–0,25 mm²**

| Od | Do | Sztuk | Długość [mm] |
|---|---|---|---|
| przetwornica VOUT | Pico VSYS (39), z diodą po drodze | 1 | 140 |
| przetwornica GND | Pico GND (38) | 1 | 140 |
| przetwornica VOUT | HC-SR04 VCC | 1 | 200 |
| Pico GND (18) | HC-SR04 GND | 1 | 250 |
| przetwornica VOUT | Hall lewy VCC | 1 | 120 |
| przetwornica VOUT | Hall prawy VCC | 1 | 80 |
| Pico GND (13) | Hall lewy GND | 1 | 160 |
| Pico GND (13) | Hall prawy GND | 1 | 120 |
| Pico 3V3 OUT (36) | 2 oporniki 10 kΩ przy GP10 i GP11 | 1 | 80 |

Razem: 1,3 m.

**sygnały, 0,14 mm²**

| Od | Do | Sztuk | Długość [mm] |
|---|---|---|---|
| Pico GP2 | sterownik BIN2 | 1 | 170 |
| Pico GP3 | sterownik SLP | 1 | 170 |
| Pico GP4 | sterownik AIN2 | 1 | 170 |
| Pico GP5 | sterownik AIN1 | 1 | 170 |
| Pico GP6 | sterownik BIN1 | 1 | 160 |
| Pico GP10 | Hall lewy OUT | 1 | 160 |
| Pico GP11 | Hall prawy OUT | 1 | 120 |
| Pico GP14 | HC-SR04 Trig | 1 | 250 |
| Pico GP15 | HC-SR04 Echo (dzielnik przy Pico) | 1 | 240 |

Razem: 1,6 m.

- Przedni koszyk zakładać plusem do przodu, tylny minusem do tyłu; złącze obu ogniw jest pośrodku.
- Oprawka bezpiecznika stoi pionowo z przodu: korek nad tacą, nakrętka pod nią, korpus przechodzi przez pokład. Plus ogniw przylutować do końcówki na samym dole, wyłącznik do bocznej; obie osłonić koszulką termokurczliwą. Położenie końcówek koszyków jest założone: skracać dopiero po przymierzeniu.
- Przewody ogniw wsunąć z boku w rozcięte otwory tacy: dwa z tyłu na minus, jeden z przodu na plus. Przewody od wyłącznika idą pod blokiem pokładu i wchodzą na pokład obok oprawki.
- Oprawka z przylutowanymi przewodami: założyć na nie nakrętkę, wsunąć oprawkę od góry w tacę, przewód plusa przesunąć rozcięciem z dużego otworu do brzegu, przełożyć nakrętkę pod tacę i dopiero wtedy wsunąć przewód w mały otwór.
- Przewody silników i Halli odsunąć od kół zębatych i nóg, przypiąć opaską.
- Elektronikę można polutować przed złożeniem: taśmy wsuwa się krawędzią przez rozcięcia 1,8 mm, z góry w przegródki i z boku w otwory pokładu 3,2 × 7 mm. Pokład i tacę trzeba obłożyć przewodami **przed** przypięciem ścianek. Wyjątek: przewody wyłącznika przylutować na końcu, po wkręceniu go w pokład. Górne otwory ścianek odsłaniają przewody od strony kół.

## Kolejność sprawdzania

1. Bez ogniw: omomierzem sprawdzić, że plus nie ma zwarcia z masą.
2. Włożyć ogniwa **bez podłączonego Pico**: za wyłącznikiem 6–8,4 V, na VOUT ok. 5 V.
3. Podłączyć Pico: na VSYS ok. 4,6–4,8 V, na 3V3 OUT 3,3 V.
4. Halle: OUT ok. 3,3 V, a przy magnesie ok. 0 V.
5. Silniki na końcu, z nogami w powietrzu (dalej: `08_program/README.md`).

**Ogniwa:** dwa jednakowe, tak samo naładowane, najlepiej z zabezpieczeniem. Ładować po wyjęciu, w ładowarce do 18650; USB w Pico ich nie ładuje.
