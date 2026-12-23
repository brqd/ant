---
name: freecad-skrypty
description: Projektowanie części i mechanizmów do druku 3D skryptami FreeCAD bez okna - od wstępnego szkicu PNG przez model i złożenie po kontrolę kolizji oraz eksport STL i STEP. Używaj, gdy użytkownik chce zaprojektować lub zmienić część, obudowę, mechanizm, zatrzask, sworzeń, oś albo koło do druku 3D, narysować szkic z wymiarami lub sprawdzić luzy i kolizje.
---

# Części do druku 3D ze skryptów FreeCAD

Ścieżki `scripts/…` są względem folderu tego skilla. Skrypty projektu trzymaj w projekcie użytkownika; `bryly.py` importuj ze skilla albo skopiuj.

## Etapy

Po każdym etapie zatrzymaj się i poproś o akceptację.

1. **Założenia:** wymiary całości, drukarka, części kupne, sposób łączenia. Decyzje zapisuj z numerem i uzasadnieniem w `projekt.md`.
2. **Szkic:** jeden lub dwa rzuty PNG (matplotlib) z głównymi wymiarami i podpisami, liczone z `params.json`. Szkic ma tylko rozstrzygnąć układ; po powstaniu modelu 3D nie jest aktualizowany, więc nie rozbudowuj go.
3. **Części:** funkcja na każdą bryłę, STL w położeniu do druku.
4. **Złożenie i ruch:** ustawienie brył, kolizje, w mechanizmach pełny cykl ruchu.
5. **Próbny wydruk** najmniejszego zestawu, korekta luzów, dopiero potem całość. Pliki dla slicera: skill `slicer-3mf`.

## Zasady

- Wszystkie wymiary w jednym `params.json`. Zmieniaj parametry i skrypty, nigdy pliki FCStd. Nie przechowuj starych wersji.
- Zaznaczaj, czy wymiar jest zmierzony, z rysunku producenta czy założony.
- Bez podpór, jeśli się da: płaska strona na stole. Poszukaj też wypustek, które po obróceniu do druku zaczynają się w powietrzu.
- Sworznie i osie drukuj na leżąco, spłaszczone od dołu, żeby warstwy biegły wzdłuż.
- Mało rodzajów części; ta sama część po obu stronach, jeśli symetria pozwala.
- Oś koła: nieruchoma, z kryzą, w ślepym otworze. Dno otworu decyduje o głębokości, więc oś nie zablokuje koła; mały otwór na wylot pozwala ją wypchnąć.
- Luzy na średnicy: wcisk 0,1, ruch 0,4. **Założenie, jeszcze niepotwierdzone wydrukiem.** Po próbie popraw tu i w `bryly.py`.

## Uruchamianie

```bash
bash scripts/fc.sh skrypt.py [zadanie]     # zadanie trafia do zmiennej ZAD; druga wartość domyślna: model
bash scripts/fc.sh scripts/przyklad.py     # test biblioteki, kilka sekund
python scripts/podglad.py wynik.png stl/*.stl
```

- FreeCAD zwraca kod 0 także po błędzie, więc skrypt musi wypisać linię `WYNIK …`, a przy błędzie `ZLE` lub `BLAD`. `fc.sh` pokazuje tylko takie linie i zwraca 1 przy błędzie.
- Długie kontrole dziel na niezależne zadania (`ZAD`) i uruchamiaj równolegle, najwyżej ok. 10 naraz.
- Położenie bryły ustawiaj przez `Placement`; `importBrep` jest szybszy niż ponowne budowanie brył w każdym zadaniu.
- `makeFillet` bywa zawodny na krótkich krawędziach. Zamiast tego zaokrąglaj obrys: `face.makeOffset2D(-r).makeOffset2D(r)`, potem `extrude`.

## `bryly.py`

| Funkcja | Działanie |
|---|---|
| `box`, `walec`, `polacz`, `ustaw` | podstawowe bryły i ustawianie |
| `sworzen(d, L, leb_d, leb_h)` | sworzeń albo oś z kryzą |
| `zatrzask(d, L, leb_d, leb_h, wcisniety)` | sworzeń rozcięty; do druku rozchylony, `wcisniety=True` do złożeń |
| `gniazdo(d, L, x0)` | bryła do wycięcia pasującego otworu |
| `odksztalcenie(d, L)` | odkształcenie ramion i siła wciskania |
| `kolizje(slownik)`, `odstep(a, b)` | kontrola złożenia |
| `eksport(nazwa, bryla, kat_stl, kat_step, os, kat, sztuk=…)` | obrót do druku, STL i STEP, sprawdzenie siatki i wymiarów |

Wzór użycia: `scripts/przyklad.py`.

## Zatrzask

- Domyślne wymiary są dobrane do sworznia Ø6 o długości ok. 17. Inne sprawdź przez `odksztalcenie`: dla PLA poniżej ok. 2%.
- Stopień 0,25 mm na stronę; 0,1 to tyle, co niedokładność druku. Dodatkowe rozchylenie 0,1 daje stały docisk.
- Przy łbie sworzeń zostaje pełny na grubość ścianki, bo tam działa ścinanie.
- Nie rozcinaj cienkich krótkich osi (np. Ø4 osadzona na 7 mm): tracą sztywność, a ramiona pękają.

## Kontrole przed oddaniem

1. Każda bryła: jedna, poprawna, siatka zamknięta, mieści się w polu druku (`eksport`).
2. Złożenie bez kolizji. Części sprężyste wstawiaj w kształcie wciśniętym.
3. Mechanizm: cały cykl, np. co 15°, oraz najmniejsze odstępy w miejscach ciasnych.
4. Koła zębate: kilka faz w obrębie jednego zęba, nie tylko jedno położenie.
5. Obejrzyj odświeżone PNG.
