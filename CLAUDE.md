# ANT: ośmionożny robot kroczący z druku 3D

Na początku sesji przeczytaj `projekt.md` (etapy, status, decyzje D1–D116) i `params.json` (wymiary). Ten plik opisuje zasady pracy; szczegóły i uzasadnienia są w `projekt.md`.

## Zasady współpracy

- Rozmowa i dokumenty po polsku, prostym językiem.
- Praca etapami: po każdym etapie zatrzymaj się i zgłoś go do akceptacji. Kolejny etap dopiero po zgodzie.
- Każdą decyzję i założenie zapisuj od razu w `projekt.md` (kolejny numer D, uzasadnienie). Decyzję zastąpioną oznacz, nie usuwaj.
- Nie przechowuj starych wersji plików: nadpisuj bieżące, usuwaj `*.FCBak` i `__pycache__`.
- Szkice i rysunki tylko jako PNG (animacja chodu jako GIF).
- Model zmieniaj wyłącznie w skryptach i `params.json`, nigdy w plikach FCStd ani przez MCP FreeCAD (MCP najwyżej do podglądu).
- Rozróżniaj wymiary zmierzone, z rysunku producenta i założone. Założone podawaj jako takie.
- `T:\3DPrint\autko.3mf` to osobny plik użytkownika, nie ruszać.

## Zasady projektowania

- Drukarka Kobra X, pole 260 × 260 × 260. Części mają się drukować bez podpór (wyjątki: trzpień belki dolnej, słupki pokładu i płytki czujnika).
- Mechanika z druku, łączona na wcisk. Kupne tylko: elektronika, silniki, śruby silników i zębnika, wkręty M2, magnesy.
- Jak najmniej rodzajów części: 8 identycznych nóg, obie ścianki to ta sama część obrócona o 180°, jeden sworzeń pionowy służy też jako łącznik kadłuba.
- Luzy na średnicy (`fit`): wcisk 0,1, części ruchome 0,4. To założenie, dopóki nie ma próbnego wydruku.
- Sworznie i osie drukowane na leżąco, spłaszczone od dołu, żeby warstwy biegły wzdłuż.
- Sworzeń pionowy (łącznik kadłuba) ma zatrzask (`snap`): `yaw_pin()` to kształt do druku z rozchylonymi ramionami, `yaw_pin(True)` wciśnięty, do złożeń i kontroli; otwór robi `gniazdo()`. Osi kół nie rozcinać (D86).
- Wszystkie koła montowane tak samo: nieruchoma oś z kryzą, wciskana w ślepy otwór ścianki. Oś nie może zablokować koła.
- Ścianka ma trójkątne otwory (`platform.truss`); wokół każdego łącznika i osi zostaje 4 mm materiału, pole przy silniku lite (D103).
- Koła ażurowe (`platform.spokes`): dysk ma 3 ramiona, szersze z otworem trzpienia; koło pośrednie 4 ramiona, bo magnesy są na 0/90/180°.
- Jeden otwór trzpienia, r = 8,03: teoretycznie 22,5° skrętu robota na obrót dysku (poślizg to zmniejszy).
- Trzpień jest sztywną częścią belki dolnej i przesuwa się w otworze dysku o kształcie klepsydry.

## Układ współrzędnych i napęd

- x do przodu, y w lewo, z w górę, mm. Osie dysków z = 70, osie nóg x = −108, −36, 36, 108.
- Z przodu czujnik HC-SR04 i wyłącznik, z tyłu Pico W (RP2040; możliwa wymiana na Pico 2 W) z USB do tyłu. Silnik prawy z przodu, lewy z tyłu.
- Zębnik jest pod kołem pośrednim x = ±72, odchylony o 33° do środka robota: oś silnika x = ±57,3, z = 47,4 (D92). Dół ścianek z = 34. Więcej niż 33° się nie da, bo zębnik zahaczy o dysk.
- Przełożenie silnik → dysk 2:1. Sąsiednie nogi przesunięte o 180°, strony względem siebie także o 180° (pilnuje tego program).
- Montaż: znak na środkowym kole pośrednim w tę samą stronę co otwór w przednim dysku (D97). Z tego wynikają `ZERO_LEFT`/`ZERO_RIGHT` w `config.py`; po zmianie magnesów, czujnika lub znaku sprawdza je `kontrola` (`kontrola_faz.py`).
- Moduł 1,5, koła 24/24/12 zębów; rozstaw nóg 72 wynika z zazębienia. 1 ząb = 15°.

## Pliki

| Miejsce | Zawartość |
|---|---|
| `params.json` | jedyne źródło wymiarów; `platform` ma pierwszeństwo przed starszymi `gear`/`body`/`cell` |
| `01_szkic_nogi/` | `kinematyka.py` i `szpikulec.py` używane przez model; szkic nogi |
| `szkice.py` | wszystkie szkice PNG z `params.json` i porównanie osi oraz kątów z modelem 3D (`rysunki`). Szkice mają być dokładne: zęby, osie, sworznie, przekroje; pominięte tylko wycięcia kół i zatrzaski |
| `02_…`, `03_…` | szkice platformy z boku (z kątami otworów w dyskach), z góry i z przodu, przekroje napędu |
| `04_model_nogi/czesci.py` | bryły części nogi |
| `05_zlozenie_nogi/` | złożenie jednej nogi |
| `06_model_platformy/platforma.py` | bryły kadłuba, kół i atrap elektroniki |
| `07_zlozenie_robota/` | cały robot, kontrola ruchu, `lista_czesci.md` (wydruki i zakupy) |
| `08_program/` | MicroPython na Pico, testy, `README.md` z opisem API |
| `09_step_do_druku/` | STEP do druku, liczba sztuk w nazwie; `wstrzymane/` = nie drukować |
| `10_druk_3mf/` | projekty 3MF dla Anycubic Slicer Next; `projekty.json` opisuje części, stoły i ustawienia, a tworzy je skill `slicer-3mf` |
| `11_wizualizacja/` | obrazy z Blendera 5.3 (`ANT_*.png`, `ANT.blend`), robi je `przebuduj.sh blender`, po `model` |
| `../.claude/skills/` | `slicer-3mf`, `freecad-skrypty`, `blender-modele`: ogólne, wspólne dla wszystkich projektów w `T:\3DPrint`; poza repozytorium ANT; bez szczegółów ANT |
| `schemat_polaczen.py`, `dlugosci_kabli.py` | schemat ideowy PNG (sprawdza piny z programem) i tabela długości przewodów wpisywana do `podłączenia.md` |
| `uklad_tasm.py` | szkic PNG z góry: ułożenie taśm i przewodów na pokładzie w 4 częściach: sterownik i sonar, Halle, zasilanie, silniki |
| `podłączenia.md` | przewody i piny; musi zgadzać się z `08_program/pico/config.py` |
| `kontrola_3d/robot.py` | uproszczony robot, używany przez etap 5; nie usuwać |

## Po każdej zmianie wymiarów

W Git Bash, w folderze `ant` (FreeCAD 26.3 bez okna):

```bash
bash przebuduj.sh model      # bryły, FCStd, STL; zawsze najpierw i do końca
bash przebuduj.sh kontrola   # kolizje, zazębienie, luzy trzpienia
bash przebuduj.sh ruch       # pełny obrót co 15°, oczekiwane „bez kolizji: 12 z 12”
bash przebuduj.sh program    # testy programu
bash przebuduj.sh rysunki    # PNG
bash przebuduj.sh gif        # animacja chodu
bash przebuduj.sh step       # STEP i porównanie z STL
bash przebuduj.sh 3mf        # projekty dla Anycubic Slicer Next
```

- Wykonaj wszystkie kontrole, wynik `ZLE`, `BLAD` albo niepusta lista kolizji oznacza, że zmiana nie jest gotowa. Obejrzyj też odświeżone PNG.
- Nie uruchamiaj `model` równolegle z innymi poleceniami, bo pozostałe czytają jego wyniki.
- Zmiana promienia otworu wymaga też zmiany `MM_PER_TURN` w `config.py` (wypisuje ją polecenie `gif`: „droga na obrot”).
- Zaktualizuj `projekt.md`, a gdy trzeba także `lista_czesci.md` i `podłączenia.md`. Tytuły rysunków mają część wymiarów wpisaną na sztywno.
- Pliki `.py`, `.json` i `.md` mogą mieć końce linii CRLF; uwzględnij to przy zamianach skryptem.

## Stan na 2026-12-23

- Nic nie jest jeszcze wydrukowane, program nie był sprawdzony na prawdziwym Pico.
- Etapy 1–8 zaakceptowane. Projekty 3MF nie mogą mieć nazw stołów: slicer 2.0.0.7 z wiersza poleceń się wtedy wysypuje (w kodzie: `PartPlate::set_plate_name` tworzy teksturę okna).
- Format projektu 3MF nie ma oficjalnego opisu. Źródło: github.com/ANYCUBIC-3D/AnycubicSlicerNext, `src/libslic3r/Format/bbs_3mf.cpp` (zapis), `src/slic3r/GUI/PartPlate.cpp` (rozmieszczenie stołów), `src/libslic3r/PrintConfig.cpp` (nazwy i wartości ustawień). Opis ustawień i wiersza poleceń: orcaslicer.com/wiki.
- **Zębnika nie drukować**: czeka na pomiar osi silnika 1:90 Bi-Metal (średnica, grubość między ścięciami, długość ścięć, wysunięcie, otwór w czole).
- Ścianki drukować dopiero po próbie luzów i przyłożeniu silnika.
- Po próbnym wydruku popraw luzy także w skillu `freecad-skrypty` (`SKILL.md` i `bryly.py`).
- Następny krok: próbny wydruk jednej nogi, dysku, koła pośredniego, dwóch osi, rozpórki i kilku sworzni z zatrzaskiem, potem korekta `fit` i `snap`.
- Do sprawdzenia na kupionych częściach: wyłącznik z podtrzymaniem i min. 3 A DC, koszyczki do 77 × 21 × 19,5, przetwornica D24V10F5 (5 V), nie F6.
- Do zmierzenia na chodzącym robocie: prawdziwy kąt skrętu (`DEG_PER_TURN`) i próg przeszkody (`OBSTACLE_STOP_MM`), pokonywanie listew 10, 15, 20 i 25 mm (potem ewentualnie czujnik 10° w dół, D91).
- Pomysły bez decyzji: serwer MCP do sterowania robotem (gdy będzie chodził), mały próbny wycinek ścianki, pomiar napięcia ogniw na GP26, żyroskop, tymczasowa poprawka drogi z czujnika odległości (D100; na razie nie wprowadzać).
