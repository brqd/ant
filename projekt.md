# ANT: ośmionożny robot kroczący z druku 3D

Dziennik decyzji i założeń projektowych, uzupełniany po każdym etapie.
Wymiary w mm. Źródłem wymiarów dla skryptów jest `params.json`.

## Etapy

| # | Etap | Status |
|---|------|--------|
| 1 | Boczny szkic nogi | zaakceptowany wraz z nowym kształtem szpikulca (2026-12-22) |
| 2 | Boczny szkic platformy | zaakceptowany (2026-12-22); potem Arduino zamienione na Pico |
| 3 | Szkic platformy z góry | zaakceptowany, wersja z 4 parami nóg (2026-12-22) |
| 4 | Model nogi | zaakceptowany (2026-12-22) |
| 5 | Model złożeniowy nogi | gotowy (2026-12-22); zamawiający podał dane do etapu 6 bez uwag do nogi |
| 6 | Model platformy (z atrapami Pico, silników, ogniw) | zaakceptowany (2026-12-22) |
| 7 | Model złożeniowy całości | zaakceptowany (2026-12-22) |
| 8 | Program dla Pico (MicroPython, API po WiFi) | zaakceptowany (2026-12-23), niesprawdzony na sprzęcie |

## Słownik

- **Trzpień napędowy** (trzpień): sztywny, krótki koniec dolnej belki, wchodzący w otwór dysku. Wcześniej nazywany „cięgnem”; zmieniono, bo cięgno przenosi tylko ciągnięcie, a ta część pracuje w każdym kierunku.
- **Dysk**: tarcza korbowa, jeden element z kołem zębatym i własną osią.

## Wymagania (od zamawiającego)

- Wymiary ok. 20 × 20 × 15 cm (L × W × H), czyli 200 × 200 × 150 mm. Po dodaniu czwartej pary nóg długość ok. 262 mm (zgoda zamawiającego na wydłużenie).
- Szkice dostarczane wyłącznie jako PNG.
- Trzpień osadzony w dysku mimośrodowo, przy obwodzie.
- Druk 3D; pierwsza wersja bez elementów niedrukowanych (wyjątki: D25); połączenia na wcisk.
- Centralna platforma: układ sterujący, pod nim silniki, nad nim bateria.
- Dwa silniki (zmiana z 2026-12-22): osobno lewa i prawa strona, różne prędkości; jeden z przodu, drugi z tyłu, mogą być skierowane na zewnątrz. Jeden sterownik obsługuje oba.
- Układ sterujący: **Raspberry Pi Pico W** (RP2040, WiFi), 21 × 51 (D101; wcześniej planowany Pico 2 W).
- Docelowo sterowanie robotem przez WiFi za pomocą prostego API.
- Zasilanie: 2 ogniwa 18650. Silnik DC z przekładnią 1:120, jedna oś (oferta Allegro 16626426806).
- **8 identycznych nóg (4 pary)**; zmiana z 2026-12-22, wcześniej 6. Model wydłużony, żeby nie zmieniać reszty projektu; każda o 2 stopniach swobody: obrót wokół osi pionowej i wokół osi poziomej wzdłuż platformy.
- Noga: człon 1 „szpikulec”, człon 2 z dwóch równoległych belek; stałe odchylenie szpikulca ok. 10° od pionu.
- Trzpień zamocowany do jednej belki członu 2 i osadzony w pionowym dysku z otworami; stopa powtarza ruch obrotowy dysku.
- Szpikulec lekko łukowaty, końce ok. 1 cm bliżej środka robota; przedłużony ponad belki o ok. 1/3 długości części dolnej, spiczasty. Obrys może składać się z dwóch łuków z zaokrąglonymi końcami.
- Trzpień i jedna z belek to jeden element (potwierdzone przez zamawiającego).
- Dyski połączone z osią silnika kołami zębatymi; przestawienie kół przy montażu zmienia cykl kroczny.

## Decyzje z etapu 1 (zaakceptowane 2026-12-22)

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D1 | (zgodne z wymaganiem) Trzpień i dolna belka to jeden wydruk; trzpień jest sztywnym przedłużeniem dolnej belki do środka robota (Ø4) i ślizga się w otworze dysku | Pręt z przegubami na obu końcach odbiera tylko 1 stopień swobody, a noga ma 2, więc byłaby niesterowana |
| D2 | Otwory dysku w kształcie klepsydry zamiast przegubów kulowych | Trzpień przechyla się do 24° i przesuwa do 2 mm; mniej części, druk bez podpór |
| D3 | Dysk wewnątrz, między osią robota a osią pionową nogi | Zwarta budowa; stopa ma ten sam kierunek obrotu co dysk, przesunięty o 180° |
| D4 | Trzy otwory w dysku: r = 5 / 7 / 9, nominalnie 7 (w etapie 2 propozycja: 6 / 7 / 9, patrz D11) | Regulacja długości kroku. Dysk ma promień 14, więc r = 7 to połowa promienia, a najbliżej obwodu jest r = 9 |
| D5 | Oś pionowa nogi 45 od osi robota, dolna belka na wysokości 70, rozstaw belek 22, długość belek 40 | Szerokość całkowita w granicach 200 |
| D6 | Wstępny rozstaw nóg 70, zmieniony w etapie 2 na 72 (patrz D8) | |
| D7 | Przełożenie silnik → dyski 2:1 | Zapas momentu ok. 3× (bez tarcia) |

## Decyzje z etapu 2 (zaakceptowane 2026-12-22)

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D8 | Koła zębate: moduł 1,5; dyski i koła pośrednie po 24 zęby, zębnik silnika 12; rozstaw nóg 72 | Rozstaw wynika z zazębienia: 2 × (18 + 18) = 72. Koła pośrednie dają wszystkim dyskom ten sam kierunek obrotu |
| D9 | Dysk i koło zębate to jeden element | Mniej części; otwory trzpienia mieszczą się wewnątrz wieńca |
| D10 | (zastąpione przez D26–D27) Koła pośrednie i zębnik tylko po stronie silnika (prawej); lewe dyski napędzane 3 osiami poprzecznymi, sześciokąt 5 mm | Mniej kół; silnik ma oś z jednej strony |
| D11 | Otwory trzpienia 6 / 7 / 9 zamiast 5 / 7 / 9 | Otwór r = 5 nachodził na oś dysku |
| D12 | Układ od dołu: silnik, osie poprzeczne, elektronika, ogniwa | Zgodny z wymaganiem; silnik mija osie z zapasem ok. 13 |
| D13 | Dolny wspornik osi pionowej nogi obniżony do Z 41–49, zwrotnica będzie dłuższa u dołu | Na poprzedniej wysokości wspornik kolidował z kołem zębatym |

## Decyzje z etapu 3 i zmiany kształtu nogi (zaakceptowane 2026-12-22)

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D14 | (zmienione przez D54: Pico z tyłu) Pico z przodu, USB skierowane do przodu, w otwartym końcu kadłuba | Programowanie bez rozbierania robota |
| D15 | Rezerwa 22 × 17 × 8 na przetwornicę 5 V i 22 × 20 × 8 na sterownik silnika, za Pico | Wejście VSYS Pico przyjmuje najwyżej 5,5 V, a dwa ogniwa szeregowo dają do 8,4 V |
| D16 | Trzpień skrócony o 1 (wystaje 5 zamiast 6 poza punkt w dysku) | Luz do ścianki wzrósł z 0,7 do 1,6; trzpień nadal wystaje z dysku o min. 2,1 |
| D17 | Ścianki boczne o grubości 4, rozstaw wewnętrzny 28 | Mieszczą Pico (luz 3,5 na stronę) i silnik dosunięty do prawej ścianki |
| D18 | (zastąpione przez D32–D35) Wstępne szerokości elementów nogi | |
| D19 | Szpikulec: obrys z dwóch łuków kołowych (R ok. 105 na zewnątrz, R ok. 532 od środka), końce zaokrąglone R2, wygięcie osi 10, największa szerokość 18 | Życzenie dot. kształtu; geometria w `01_szkic_nogi/szpikulec.py` |
| D20 | Odchylenie 10° od pionu mierzone wzdłuż prostej łączącej oba końce szpikulca | Szpikulec nie jest już prosty |
| D21 | Szpic wystaje 23 nad górny sworzeń (1/3 z 70) | Wysokość całkowita ok. 142, mieści się w 150 |
| D22 | Silnik opiera się o wewnętrzną stronę prawej ścianki; mocują go 2 śruby M3 × 30 z nakrętkami, a ustala sworzeń Ø4,1 w gnieździe ścianki | Uwaga zamawiającego. Łby śrub mieszczą się przed kołami (luz 1,5) |
| D23 | Zębnik z tuleją Ø11 przechodzącą przez otwór Ø12 w ściance; osadzenie na osi 8,8; przykręcony śrubką w czoło osi (wstępnie Ø2,5) | Uwaga zamawiającego: pewne trzymanie na wale |
| D24 | Koło pośrednie obraca się swobodnie na nieruchomej osi o dwóch średnicach: czop Ø6 pod kołem, kołnierz Ø10 między ścianką a kołem, trzon wciskany od zewnątrz w ściankę z tuleją (długość osadzenia 10). Od zewnątrz koło trzyma zatyczka Ø10 wciskana w oś; luz wzdłuż osi 0,2 na stronę | Życzenie zamawiającego: koło ma być trzymane z obu stron |
| D25 | Wyjątek od zasady „bez elementów niedrukowanych”: na każdy silnik 2 śruby M3 z nakrętkami i 1 śrubka zębnika (razem 4 + 2) | Wynika z D22 i D23; pozostałe połączenia na wcisk |
| D26 | Dwa silniki skierowane na zewnątrz: prawy z przodu (oś na X = +36), lewy z tyłu (X = −36); lewa strona to prawa obrócona o 180° | Obok siebie nie mieszczą się: 2 × 18,8 = 37,6 przy 28 między ściankami. Silniki wystają 7 poza kadłub, ale nie poza obrys kół zębatych |
| D27 | Każda strona ma pełny zestaw: komplet dysków i kół pośrednich oraz 1 zębnik (liczby: D43); brak wspólnych osi poprzecznych | Warunek niezależnych prędkości |
| D28 | Dysk ma własną oś Ø7 (jeden element), łożyskowaną w tulei ścianki o długości 12, z zatrzaskiem od środka | Zastępuje oś sześciokątną |
| D29 | Otwór trzpienia w dysku z dwóch stożków od obu stron; w przewężeniu Ø4,6 na trzpień Ø4, stożek otwarty o 3° więcej niż przechył trzpienia (przywraca D2) | Życzenie zamawiającego: swobodny ruch w każdą stronę przy możliwie małym luzie |
| D31 | (zastąpione przez D83) Otwory trzpienia r = 7 / 8 / 9 (zastępuje D11) | Stożek otworu r = 6 nacinałby oś dysku Ø7 |
| D30 | **Propozycja:** czujnik położenia na każdą stronę (magnes w kole pośrednim, czujnik Halla w ściance) | Bez niego sterownik nie zna fazy stron, patrz niżej |
| D32 | Belki dwustronne: każda ma 2 policzki (grubość 3) po bokach zwrotnicy i szpikulca, połączone poprzeczką; belka jest jednym elementem | Życzenie zamawiającego; sworznie podparte z obu stron, noga się nie skręca |
| D33 | Dolna belka ma dodatkowo mostek po wewnętrznej stronie zwrotnicy, z którego wychodzi trzpień napędowy | Trzpień musi leżeć w osi nogi, a policzki biegną po bokach |
| D34 | 4 sworznie poziome Ø4 z łbem Ø7 i zatyczką Ø7 wciskaną w sworzeń; ciasno w policzkach, luźno w zwrotnicy i szpikulcu | Ø4 zamiast Ø5 zwiększa ściankę szpikulca przy otworze z 1,8 do 2,3 |
| D35 | (uzupełnione przez D85) 2 sworznie pionowe Ø6 z łbem Ø10, od góry i od dołu przez wsporniki, wciskane w zwrotnicę na 8; obracają się we wspornikach | Bez zatyczek: łeb i wcisk wystarczają |
| D36 | Szpikulec i zwrotnica grubości 9; szerokość nogi z zatyczkami 18,8 | |
| D37 | Czujnik położenia: moduł Halla na każdą stronę, przykręcony od wewnątrz ścianki, czujnik przechodzi przez ściankę | Przyjęte przez zamawiającego (zastępuje propozycję D30). **Brak wymiarów modułu** |
| D38 | Na kole pośrednim bez napędu 3 kawałki taśmy magnetycznej (0°, 90°, 180°; czwarte miejsce puste jako znacznik), wgłębienia pasujące też do magnesów Ø4 × 2 | Taśma wg zamawiającego; przed klejeniem sprawdzić, czy moduł reaguje z ok. 1 mm |
| D39 | Ogniwa przesunięte o 10 do tyłu, sterownik i przetwornica o 6 do tyłu | Wolna przestrzeń przy antenie Pico 2 W (koniec przeciwny do USB) |

### Sterowanie przez API (propozycja, do realizacji po mechanice)

- HTTP po WiFi: `GET /status` (napięcie, faza stron, stan), `POST /move` (`left`, `right` od −100 do 100), `POST /stop`.
- Zatrzymanie robota po utracie łączności (brak polecenia przez ok. 1 s).
- Pico samo utrzymuje przesunięcie stron 180°; API podaje tylko prędkości.
- Wejścia Pico: najwyżej 3,3 V z czujników; sprawdzić podciąganie wyjścia na module Halla.

Części jednej nogi: szpikulec, belka górna, belka dolna z trzpieniem, zwrotnica, 4 sworznie poziome, 4 zatyczki, 2 sworznie pionowe (14 szt., na robota 112).

### Stabilność przy niezależnych stronach

Statyczny przechył kadłuba (r = 7, wolny ruch, twarde podłoże), skrypt `01_szkic_nogi/stabilnosc.py`:

| Przesunięcie faz lewa/prawa | 180° | 170° | 150° | 120° | 90° | 0° |
|---|---|---|---|---|---|---|
| Przód–tył | 0° | 1,8° | 5° | 11° | 15° | 21° |
| Na boki | 0° | 0,7° | 2° | 4° | 4° | 0° |

- Obrót w miejscu (strony przeciwbieżnie, fazy L = −P): przechył 0° w obu osiach.
- Fazy 0/120/240 w obrębie strony: przód–tył co najmniej 9° przy każdym przesunięciu, więc gorzej niż chód trójpodporowy z synchronizacją.

Tabela dotyczy wersji z 3 parami nóg i jest powodem przejścia na 4 pary.

### 4 pary nóg

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D40, D41 | Wycofane (ograniczenia programu dla 3 par nóg) | Niepotrzebne przy 4 parach |
| D42 | Miękkie końcówki stóp (np. TPU): opcja, do decyzji | Łagodzą zmianę podpory i poprawiają przyczepność |
| D43 | 4 pary nóg, rozstaw bez zmian 72, fazy w obrębie strony 0/180/0/180. Na stronę 4 dyski, 3 koła pośrednie, 1 zębnik; wszystkie części takie same jak wcześniej | Decyzja zamawiającego. Przechył przód–tył 0° przy każdym przesunięciu stron, na boki do 4° |
| D44 | Kadłub 236 zamiast 164; silniki przy skrajnych parach nóg, jak wcześniej | Jedna podziałka (72) więcej |
| D45 | Ogniwa na środku robota, Pico na końcu kadłuba (zastępuje D39; od D54 na tylnym) | Środek ciężkości na środku; antena 31 od ogniw |
| D46 | Czujniki Halla przy środkowych kołach pośrednich (X = 0), po jednym na stronę | Oba środkowe koła są wolne |

Zapas środka ciężkości przód/tył: 57 przy przesunięciu stron 180°, najmniej 21 (strony zrównane).
Części nóg: 8 × 14 = 112.
**Do ustalenia:** pole robocze drukarki. Ścianka ma 236 długości; jeśli się nie zmieści, będzie dzielona i łączona na wcisk.

Odrzucone: odchylenie skrajnych nóg o 10° w przód i w tył (D47–D49; sprawdzone i wycofane na życzenie zamawiającego 2026-12-22; wszystkie osie pionowe nóg leżą na wprost osi dysków).
Odrzucone: otwór w ściance na cały silnik i obniżenie dolnych wsporników (wycofane na życzenie zamawiającego; D13 pozostaje w mocy).
Odczytane ze skali wymiarówki, do sprawdzenia na silniku: sworzeń Ø4,1 × 2,1, 22,3 od końca przekładni w linii osi; opaska wystaje ok. 0,8 od strony osi (w ściance będzie płytkie wybranie 1,2).
Do zmierzenia: średnica otworu w czole osi (na wymiarówce Ø1,9), od niej zależy śrubka zębnika.

Obrys całkowity z ruchem nóg: ok. 270 × 201 × 142 z czujnikiem odległości (262 bez niego) (wcześniej podane 186 × 186 nie uwzględniało wybrzuszenia łuku szpikulca). Odstęp między sąsiednimi nogami w chodzie trójpodporowym: min. 25.


## Czujnik odległości HC-SR04 (położenie zaakceptowane 2026-12-22)

Życzenie zamawiającego z 2026-12-22: miejsce na czujnik z przodu robota, po przeciwnej stronie niż płytka Pico. Zdjęcie i wymiary: `czujnik/`.

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D54 | Pico przeniesione na tył, USB skierowane do tyłu; przodem jest koniec z czujnikiem | Napęd jest symetryczny, reszta układu bez zmian |
| D55 | Czujnik na płytce montażowej 46 × 20 × 4 (część kadłuba) nad tacą, oś 118 nad ziemią; 4 słupki 3 mm i 4 wkręty Ø2 | Z dala od kół i trzpieni; czoło czujnika 5 przed nogami, więc nie zasłaniają wiązki |
| D56 | Wtyczka w dół, przewody pod tacą do Pico | Wolne miejsce przed kadłubem |

- Z rysunku: płytka 43 × 20, głębokość 15, otwory co 40 w poziomie. **Do zmierzenia:** pionowy rozstaw otworów (przyjęto 16), ich średnica (przyjęto 2), rzeczywista szerokość płytki (miejsce jest do 46).
- Zasilanie 5 V z przetwornicy. Wyjście Echo ma 5 V, a Pico przyjmuje 3,3 V: potrzebny dzielnik, np. 1 kΩ i 2 kΩ.
- Ograniczenie: czujnik jest wysoko, więc niskie przeszkody tuż przed robotem może pominąć.

## Etap 4: model części nogi (zaakceptowany 2026-12-22)

Pliki w `04_model_nogi/`: `noga_czesci.FCStd`, `stl/` (położenie do druku), `czesci_nogi.png`. Bryły tworzą skrypty `czesci.py` i `buduj.py` z `params.json`; zmiany wymiarów wprowadzać tam, nie w FCStd.

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D50 | Luzy na średnicy: wcisk 0,1, obrót 0,4 (`fit` w `params.json`) | Założenie, do korekty po wydruku próbnym |
| D51 | Sworznie spłaszczone z jednej strony, druk na leżąco | Bez podpór; warstwy biegną wzdłuż sworznia, więc trudniej go złamać |
| D52 | Zatyczka: czop Ø2 × 5 wciskany w otwór sworznia | Ścianka sworznia przy otworze 0,65–0,95 |
| D53 | Fazki: szpikulec 0,8, zwrotnica 1, końce sworzni 0,4 | Łatwiejszy montaż |

- Numery D47–D49 dotyczą wycofanego odchylenia nóg.
- Podpora potrzebna tylko pod trzpieniem dolnej belki (2 nad stołem, długość ok. 13).
- Kontrole: bryły poprawne, siatki zamknięte, brak kolizji w nodze przy pochyleniu belek −24°, 0° i 24°.
- Noga 26,9 cm³, najwyżej 33 g z PLA (pełne wypełnienie); 8 nóg do 267 g. Zakładana masa robota 400 g jest więc zaniżona; moment policzyć ponownie w etapie 6.

## Etap 5: model złożeniowy nogi (zaakceptowany)

Pliki w `05_zlozenie_nogi/`: `noga_zlozenie.FCStd` (14 części, uproszczony dysk i fragment ścianki), `noga_zlozenie.png`, `noga_ruch.gif`. Skrypty: `zlozenie.py`, `rysunek.py`.
Pracujemy na skryptach, nie przez MCP (decyzja zamawiającego).

- D58: sworzeń pionowy dłuższy o 0,2, otwór w zwrotnicy głęboki dokładnie na 8. Sworzeń opiera się o dno i zostawia 0,2 luzu przy każdym łbie; wcześniej luz wynosił 0 i noga mogłaby się zaciskać. Zmienia pliki STL `sworzen_pionowy` i `zwrotnica` z etapu 4.
- Ruch sprawdzony co 15° dla otworów r = 7, 8 i 9: bez kolizji. Najmniejsze luzy (r = 7): trzpień w dysku 0,17, trzpień od ścianki 2,2, belki od zwrotnicy i szpikulca 0,4 na stronę.
- Montaż: 1. belki nasunąć na zwrotnicę, 2. sworznie poziome z zatyczkami, 3. szpikulec między belki, sworznie i zatyczki, 4. trzpień wsunąć w otwór dysku, zwrotnicę między wsporniki, 5. wcisnąć sworznie pionowe z góry i z dołu.

## Etap 6: model platformy (zaakceptowany 2026-12-22)

Pliki w `06_model_platformy/`: `platforma.FCStd`, `stl/` (10 plików do druku), `platforma.png`, `platforma_rozstrzelona.png`, `czesci_platformy.png`. Skrypty: `platforma.py`, `buduj.py`, `rysunek.py`. **Model ma pierwszeństwo przed szkicami z etapów 2 i 3** (szkice nie pokazują zmian D59–D66).

Dane od zamawiającego: drukarka Kobra X, pole 260 × 260 × 260; HC-SR04 45 × 20, otwory Ø2 w rozstawie 40 × 15; Hall A3144 w obudowie TO-92 bez płytki, wklejany w ściankę, opornik na kablu.

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D59 | Ogniwa jedno za drugim, w dwóch pojedynczych koszyczkach 77 × 21 × 19,5 (zastępuje D57) | Mieszczą się między ściankami, ścianka jest płaska |
| D60 | Obie ścianki to ta sama część, obrócona o 180°; wewnętrzna strona płaska, wszystkie wypustki na zewnątrz | Druk bez podpór, w całości (236 z 260) |
| D61 | Pokład, taca, płytka czujnika i 2 rozpórki łączą ścianki 22 łącznikami na wcisk; łącznik to ten sam sworzeń pionowy co w nodze | Jeden rodzaj części |
| D62 | (zastąpione przez D67) Oś dysku w tulei od zewnątrz (długość 8,2 zamiast 12), zabezpieczona zaślepką z czopem Ø3 zamiast zatrzasku (zmienia D28) | Płaska ścianka; pewniejsze niż zatrzask |
| D63 | (zastąpione przez D67) Oś koła pośredniego wciskana od środka: łeb Ø10 przy ściance, czop Ø6 pod kołem; kołnierz jest częścią ścianki (zmienia D24) | Nadal nieruchoma, dwie średnice, koło trzymane z obu stron |
| D76 | Sterownik silników Adafruit 3297 (DRV8833), 25,4 × 17,78, dwa otwory co 20,32. W pokładzie dwa słupki na wkręty Ø2 i dwa podparcia zamiast opaski | Wybór zamawiającego 2026-12-23; wymiary z rysunku płytki |
| D77 | Przetwornica Pololu D24V10F5 (12,7 × 17,8 × 3,6) w gnieździe wpuszczonym w pokład, na klej na gorąco; wnęki na klej po bokach, otwór pod polami lutowniczymi | Płytka nie ma otworów; wypukła ramka wymagałaby podpór w druku |
| D79 | Wyłącznik przyciskowy (otwór Ø12, ramka 15,5) z przodu, pod czujnikiem odległości; ścianka 3 mm jest częścią pokładu wydłużonego z przodu o 7,5 | Rysunek zamawiającego 2026-12-23; potrzebuje 29 głębokości, w poprzek jest tylko 28 |
| D80 | Silnik TT 1:90 Bi-Metal zamiast 1:120, zasilany do 6 V, w programie najwyżej 45 mm/s | Metalowe koła, prąd zatrzymania 0,8–1,0 A; 113 obr./min przy 6 V |
| D81 | Otwory silnika w ściance podłużne (19,7–20,9 od osi), głębsze miejsce na zaczep (1,5) | Pasują do obu rysunków silnika. **Zębnik czeka na pomiar osi** (Ø5 stalowa; rysunek pokazuje Ø5,4 / 3,7 z tworzywa) |
| D82 | Pliki STEP do druku w `09_step_do_druku/` (skrypt `eksport_step.py`), po jednym na część, liczba sztuk w nazwie, położenie do druku; zębnik osobno w `wstrzymane/` | Życzenie zamawiającego; zębnik czeka na pomiar osi silnika |
| D83 | Jeden otwór trzpienia, r = 8,03 (zastępuje D31). Teoretycznie, bez poślizgu, jeden obrót dysku jedną stroną skręca robota o 22,5°, czyli 90° to 4 obroty. Droga na obrót przy jeździe prosto 69,6 | Decyzja zamawiającego 2026-12-23: po skręcie nogi wracają do pozycji z kalibracji; otworów różniących się o 1 mm nie widać na oko. Poślizg zmniejszy kąt, wg uproszczonego obliczenia o ok. 13% |
| D84 | Dysk ażurowy z 3 ramionami (12 z otworem trzpienia, pozostałe po 8), koło pośrednie z 4 ramionami po 7,5; wieniec od promienia 13 (`platform.spokes`) | Życzenie zamawiającego. Koło pośrednie ma 4 ramiona, bo magnesy są co 90°. Przy zatrzymanym silniku ugięcie zębów ok. 0,035 przy luzie 0,11 (koło pełne: 0,018), naprężenie ok. 3 MPa |
| D85 | Sworzeń pionowy, czyli łącznik kadłuba, zakończony zatrzaskiem: rozcięcie 1,2 od 4,5 pod łbem do końca, ramiona rozchylone, stożek +0,3 na stronę, zwężony koniec. Otwory w pokładzie, tacy, rozpórkach, płytce czujnika i zwrotnicy mają pasujący stożek i komorę szerszą o 0,25 na stronę (`snap` w `params.json`, rysunek `06_model_platformy/zatrzask.png`) | Życzenie zamawiającego 2026-12-23. 0,25 zamiast proponowanego 0,1, bo 0,1 to tyle, co niedokładność druku; 0,1 to dodatkowe rozchylenie dające stały docisk. Wg obliczeń: odkształcenie ramion ok. 1,6%, wciskanie ok. 23 N, wyciąganie ok. 20 N na sztukę |
| D86 | Osie kół bez rozcięcia | Ramiona Ø4 miałyby tylko ok. 4 długości: odkształcenie 2,4–3,9% (ryzyko pęknięcia PLA), a oś w najgorszym ustawieniu uginałaby się 3–4,5 razy bardziej (przy 25 N 0,07–0,09 zamiast 0,02; luz zębów 0,11) |
| D64 | Kąt przyporu zębów 25° | Zębnik o 12 zębach bez podcięcia; luz między zębami ok. 0,11 |
| D65 | Gniazdo Halla wysunięte do 0,5 od koła (D102), zamknięte od przodu warstwą 0,4; czujnik wkleja się od środka, opisem do koła | Ścianka jest 4,5 od koła, za daleko dla magnesu |
| D67 | Dyski i koła pośrednie montowane tak samo: wspólna oś Ø4 z kryzą Ø5,8 × 1,2, drukowana na leżąco, wkładana od zewnątrz przez koło i wciskana w ściankę (14 szt.). Koło obraca się z luzem 0,4. Zaślepki usunięte | Decyzja zamawiającego 2026-12-22. Średnica ograniczona przez trzpień, który przechodzi obok kryzy dysku |
| D68 | Otwór na oś jest ślepy: koniec osi opiera się o dno (Y 15) i zostawia kołu 0,5 luzu wzdłuż osi. Od środka otworek Ø2 do wypchnięcia osi | Życzenie zamawiającego: oś nie może zablokować koła |
| D69 | Kryza schowana 0,6 w wgłębieniu dysku i koła (Ø6,4) | Bez tego przy otworze r = 9 belka mijała kryzę tylko o 0,16; teraz min. 0,76 |
| D66 | Wkręty do tworzywa Ø2 (M2): 4 do Pico, 2–4 do HC-SR04, łeb najwyżej Ø3,5 | Mocowanie elektroniki |

- Luzy w miejscach ruchomych: 0,4 na średnicy (koła i dyski na osi, sworznie), łącznie 0,5 wzdłuż osi, trzpień w dysku 0,6, wcisk 0,1.
- Magnesy Ø4 × 2 we wgłębieniach koła środkowego (0°, 90°, 180°). A3144 reaguje na biegun południowy od strony opisu. Taśma magnetyczna może być za słaba: sprawdzić przed klejeniem.
- Montaż: 1. każda ścianka osobno: Hall, silnik; 2. pokład, taca, rozpórki i płytka czujnika między ścianki; 3. druga ścianka; 4. łączniki z zatrzaskiem, po kolei od zewnątrz; 5. dyski, koła i zębnik, na końcu osie od zewnątrz; 6. nogi. Łączników nie da się włożyć po założeniu kół.
- Kontrole: brak kolizji w platformie, zazębienie w 8 fazach zęba, ruch 8 nóg co 15° (r = 7). Czoło czujnika X = 139, długość robota ok. 270.
- Masa przy pełnym wypełnieniu: platforma 417 g, nogi 267 g; z silnikami, ogniwami i elektroniką ok. 0,9 kg. Moment na dyskach ok. 135 Nmm (r = 8,03) wobec 312 Nmm dopuszczalnych z obu silników, czyli zapas ok. 2,3× bez tarcia.
- Rozstaw i wymiary koszyczków, sterownika i przetwornicy są założone.

## Etap 7: model złożeniowy całości (zaakceptowany 2026-12-22)

Pliki w `07_zlozenie_robota/`: `ANT.FCStd` (platforma, atrapy i 8 nóg jako osobne grupy), `ANT.png`, `ANT_chod.gif`, `lista_czesci.md`. Skrypty: `robot_calosc.py`, `rysunek.py`.

- Wymiary z ruchem nóg: 272 × 199 × 145 (r = 8,03).
- Bez kolizji w pełnym obrocie co 15° dla otworu r = 8,03, wcześniej także dla 7, 8 i 9 (prawdziwe zęby, kadłub i atrapy).
- Droga na obrót dysku: 69,6 (r = 8,03).
- Masa ok. 0,93 kg przy pełnym wypełnieniu, ok. 0,75 kg przy zalecanych ustawieniach druku (masy części kupnych przyjęte). Środek ciężkości 2–3 przed środkiem robota, wymagane do ok. 20.
- Jazda do przodu: patrząc z prawej strony robota (przód po prawej) dyski obracają się zgodnie z ruchem wskazówek zegara. Silniki są zwrócone w przeciwne strony, więc ich bieguny muszą być podłączone odwrotnie.
- Wyłącznik dodany (D79). Zabezpieczenie ogniw: ogniwa z wbudowanym zabezpieczeniem i bezpiecznik 3 A na przewodzie.

## Etap 8: program (zaakceptowany 2026-12-23)

Pliki w `08_program/`: `pico/` (do wgrania), `test/`, `README.md` (podłączenie, uruchomienie, API).

| ID | Decyzja | Uzasadnienie |
|----|---------|--------------|
| D70 | MicroPython, API HTTP + JSON | Decyzja zamawiającego 2026-12-22 |
| D71 | Jeden czujnik odległości | Decyzja zamawiającego |
| D72 | Sieć ustawiana w dowolnej chwili przez `POST /wifi`; nieudana próba wraca do poprzedniej sieci, a bez niej robot tworzy własną | Życzenie zamawiającego; robot nie traci łączności |
| D73 | Synchronizacja tylko przy równych prędkościach stron; gdy słabszy silnik nie nadąża, zwalniają obie | W symulacji strony rozjeżdżały się inaczej o 38° |
| D74 | Ruch wygasa po `time_s` (domyślnie 2 s); zablokowana noga zatrzymuje robota | Utrata WiFi albo zacięcie |
| D75 | (prędkość i napięcie zastąpione przez D80) Najwyżej 35 mm/s i 4,5 V na silniku, liczone dla 7,4 V z ogniw szeregowo (połączenie szeregowe: założenie) | Zalecenie dla silnika |
| D87 | Claude steruje robotem przez API, nie przez REPL (REPL tylko do programowania przez USB) | Akceptacja zamawiającego 2026-12-23; REPL przerywa program i omija zabezpieczenia |
| D88 | Zadania `/walk` (odległość) i `/turn` (kąt, jedną stroną, 22,5° na obrót dysku) z wynikiem w `/status` | Claude odpowiada z opóźnieniem, więc zleca całe zadania. Kąt bez poprawki na poślizg |
| D89 | Robot sam staje, gdy przeszkoda jest bliżej niż 150 mm od czujnika; cofanie i skręt do tyłu dozwolone | Próg założony, do sprawdzenia na robocie |
| D91 | Czujnik odległości zostaje poziomo do prób; bez zapamiętywania przeszkód w programie | Decyzja zamawiającego 2026-12-23. Przy wiązce ok. ±15° (typowa, nie zmierzona) 150 mm przed przeszkodą widać rzeczy od ok. 65 mm wysokości, więc niski próg nie zatrzyma robota. Szacowana wysokość do pokonania: 15–20 mm (stopa unosi się do 30, kadłub min. ok. 34 nad podłogą po D92). Gdy robot będzie wchodził na zbyt wysokie przedmioty: odchylić czujnik ok. 10° w dół, nie w górę |
| D92 | Silnik z zębnikiem przesunięty o 33° po obwodzie koła pośredniego, do środka robota (`platform.motor_angle`): oś 4,4 wyżej i 14,7 bliżej środka. Dół ścianek 34 zamiast 29, rozpórki i dolne okna o ok. 5 wyżej. Szpikulce bez zmian | Decyzja zamawiającego 2026-12-23: brzuch min. 34 nad podłogą zamiast 29, wysokość robota bez zmian. Zębnik mija zęby dysku o 1,8 w złożeniu (teoretycznie min. ok. 1,1). Dolny pas ścianki pod oknami nadal ok. 5; materiał pod otworami śrub silnika ok. 2,8 |
| D93 | Gotowe projekty 3MF dla Anycubic Slicer Next w `10_druk_3mf/` (opis `projekty.json`, tworzy je skill `slicer-3mf`): `1_proba`, `2_nogi`, `3_kadlub`; ustawienia przypisane do każdej części. PLA, dysza 0,4, warstwa 0,2. Koła, belki, szpikulce, zwrotnice: 4 obrysy, 40%; sworznie, zatyczki, osie: 100%; kadłub: 3 obrysy, 25%. Dno i góra grube jak ściany boczne: 8 warstw przy 4 obrysach (1,6), 6 przy 3 (1,2); liczy to skill | Życzenie zamawiającego 2026-12-23 |
| D94 | Podpory drzewkowe także pod słupkami pokładu i płytki czujnika (wyjątek od druku bez podpór) | Przy druku na krawędzi słupki wystają w bok i zaczynają się w powietrzu; wykryło to próbne cięcie |
| D107 | Wizualizacja w Blenderze (`11_wizualizacja/`): wydruki miedziane, ogniwa i silniki niebieskie | Życzenie zamawiającego 2026-12-23. Bez przewodów i bezpiecznika |
| D108 | Sterownik na nóżkach 4–7 i 9 (GP2–GP6); dla TB6612 PWM na GP7 i GP8. Wcześniej: GP2, GP3, GP6, GP7, GP9 | Cztery nóżki obok siebie, taśma zaginana raz. Zgoda zamawiającego 2026-12-24 |
| D109 | Położenie pól sterownika ze zdjęcia producenta (`driver.pads`). Kolejność żył dopasowana do płytki: GP6 BIN1, GP2 BIN2, GP3 SLP, GP4 AIN2, GP5 AIN1 (taśma T1 zagięta o 90° przy Pico i drugi raz przy sterowniku). Kanał B: silnik lewy (z tyłu), kanał A: prawy (z przodu). Zasilanie do pól VMotor | Po dwóch zagięciach żyły T1 trafiają na pola po kolei, a przewody silników się nie krzyżują; pola VMotor mają zabezpieczenie przed odwrotną biegunowością. Zdjęcie od zamawiającego 2026-12-24 |
| D110 | Położenie pól przetwornicy ze zdjęcia producenta (`buck.pads`): elementami do góry, polami do Pico, od lewej strony robota PG, SHDN, VIN, GND, VOUT | Opis na płytce jest od spodu, więc widok z góry jest lustrzany. Zdjęcie od zamawiającego 2026-12-24 |
| D111 | `uklad_tasm.png` ma cztery części: taśmy sterownika i sonaru, czujniki Halla, zasilanie, silniki; bez przekroju szczelin | Życzenie zamawiającego 2026-12-24 |
| D112 | (wymiary otworów zmienione w D114) Przejścia taśm pod pokład 5 × 10,5 zamiast dwóch 12 × 16 (`platform.cable_hole`): po lewej x = −34,5 (T6) i 32,5 (T7), po prawej x = −26,5 (T3, T4). Przegródka z przodu x = 88 zamiast 104, nowa półprzegródka po prawej x = 32,5. Szczelina przegródki przy Pico wyższa: 4 mm (`rear_h`) | Stare otwory były w części pod blokami tacy i nie trzymały taśm; T2 biegła 160 mm bez podparcia. Taśmy przełożyć przed lutowaniem. Otwory mieszczą 4 żyły w rastrze 2,54 (informacja zamawiającego); przy Pico przechodzi 15 żył. Zgoda zamawiającego 2026-12-24 |
| D113 | Oprawka bezpiecznika 5 × 20 (otwór 11,5) pionowo przez tacę i pokład, x = 77,9 (`fuse`); koszyki cofnięte o 7–7,8 (`platform.holder_x`), plus z przodu, minus z tyłu. Szczeliny tacy przy x = ±81,5 zastąpione okrągłymi otworami (`platform.tray_wire`), min. 0,9 od brzegu | Pomysł zamawiającego 2026-12-24: krótsza droga ogniwo – bezpiecznik – wyłącznik. Ścianka jest w tych miejscach ażurowa i nie utrzymałaby przewodów w wycięciu przy brzegu. Wymiary oprawki poza otworem i długością 38 są PRZYJĘTE: zmierzyć przed drukiem tacy i pokładu |
| D114 | Rozcięcia 1,8 mm (`platform.cable_slit`) do wsuwania polutowanych taśm: w środku nad każdą szczeliną przegródek oraz od każdego otworu przewodów w pokładzie i tacy do brzegu. W tacy także rozcięcie od otworu oprawki do otworu plusa. Otwory taśm w pokładzie 3,2 × 7 zamiast 5 × 10,5; otwór obok oprawki 5 × 7 | Życzenie zamawiającego 2026-12-24: zakładać elektronikę już polutowaną, a pokład ma nie być zbyt delikatny. Założona grubość taśmy do 1,5: 4 żyły w rastrze do 1,5 mieszczą się płasko (6 mm), 3 żyły w rastrze 2,54 też (6,6), 4 żyły w rastrze 2,54 trzeba złożyć na pół. Przy otworze zostaje 19 mm litego pokładu zamiast 15,5 |
| D115 | Skille przeniesione z `ant/.claude/skills/` do wspólnego `T:\3DPrint\.claude\skills`; `przebuduj.sh 3mf` używa `../.claude/skills/` | Życzenie zamawiającego 2026-12-24: jeden zestaw skilli dla wszystkich projektów. Treść plików 3MF bez zmian. Samo repozytorium ANT nie zawiera już generatora 3MF |
| D116 | W plikach 3MF każda sztuka jest osobnym obiektem (`sworzen_poziomy_1`, `_2`…), a nie kopią jednego | Zgłoszenie zamawiającego 2026-12-26: slicer 2.0.0.7 wyłączał się przy zmianie filamentu sworzni. To błąd slicera dla zaznaczonej kopii (instancji). Bryły, ustawienia i ułożenie bez zmian |
| D106 | Połączenia z taśmy przewodów (`uklad_tasm.png`): T1 5 żył, T2 4, T3 i T4 po 3, T5 2, silniki T6 i T7 po 4 żyły łączone po 2. Obwód ogniw osobnymi przewodami 0,5 mm² | Życzenie zamawiającego 2026-12-23. Raster taśmy 1,27 to założenie; cienka taśma nie nadaje się na prąd ogniw. Przewody od wyłącznika wracają górą przez przednią przegródkę |
| D105 | Bloki tacy przy x = ±44 podcięte od dołu o 1,5 na środkowych 22 mm (`platform.tray_block_cut`) | Nad pokładem zostawało tylko 1,5 na przewody, teraz 3; przewód 0,5 mm² ma ok. 2 |
| D104 | (położenia zmienione w D112) Dwie poprzeczne przegródki na pokładzie (`platform.cable_rib`): x = −57 (przy Pico) i x = 104 (z przodu); każda ma 2 szczeliny 10,5 × 2,5. Końce szczelin skośne, bez podpór | Życzenie zamawiającego 2026-12-23 (ok. 2 mm wysokości; przyjęto 2,5, żeby wszedł przewód 0,5 mm²) |
| D103 | Ścianka z trójkątnymi otworami (`platform.truss`): kolumny po 48, dół 38–62, góra 78–109, poprzeczki i obwódki łączników 4, pas z osiami 16, pole przy silniku lite. Zastępuje prostokątne okna | Życzenie zamawiającego 2026-12-23. Ugięcie policzone dla litego PLA (E = 2500 MPa), 5 N na końcach uchwytów nogi: do 0,37 zamiast 0,32 mm; oś dysku bez zmian (0,002 mm). Przewody przypinać: górne otwory odsłaniają poziom elektroniki od strony kół |
| D102 | Przód gniazda Halla przesunięty o 0,1 w stronę koła (`hall.front_y` 22,0): zamknięcie leży na wysokości druku 7,6–8,0, równo dwie warstwy | Na wydruku wyszła jedna warstwa, bo 7,5–7,9 nie trafiało w granice warstw 0,2. Wydrukowana ścianka nadaje się do użycia. Cienkie ścianki poziome dawać na wielokrotności 0,2 od stołu |
| D101 | Na razie Raspberry Pi Pico W (RP2040, CYW43439) zamiast Pico 2 W; wymiana, gdy pojawi się potrzeba | Decyzja zamawiającego 2026-12-23. Te same wymiary, piny i napięcia; program używa tylko funkcji wspólnych dla obu, inny jest tylko plik MicroPythona |
| D100 | Drogi na obrót (`MM_PER_TURN`) nie kalibrować i nie poprawiać automatycznie. Pomysł na później: bardzo mała, tymczasowa poprawka z czujnika odległości, po kilku metrach wracająca do 1 | Decyzja zamawiającego 2026-12-23: podłoże się zmienia, więc jednorazowy pomiar nie ma sensu |
| D99 | Skala silników (`scale`) zapamiętywana osobno dla każdej strony: zapis na postoju, gdy zmieni się o ponad 5% (`settings.keep_scale`) | Decyzja zamawiającego 2026-12-23. Równiejsza jazda od włączenia do rozpoznania położenia |
| D98 | Schemat ideowy `schemat_polaczen.png` i długości przewodów w `podłączenia.md`: droga po kątach prostych przez otwory w pokładzie i tacy + 30 mm | Życzenie zamawiającego 2026-12-23. Założone: bezpiecznik na pokładzie z przodu, plus ogniw z przodu, minus z tyłu |
| D97 | Znak na zewnętrznej stronie koła pośredniego (wgłębienie Ø1,8 × 0,8, naprzeciw wrębu, `platform.mark`). Na środkowym kole każdej strony wskazuje tę samą stronę co otwór w przednim dysku: góra/góra, dół/dół. Kąty zerowe na stałe w programie: `ZERO_LEFT` 187,5, `ZERO_RIGHT` 352,5; `/calibrate` usunięte. Zgodność z modelem 3D sprawdza `kontrola_faz.py` | Zgoda zamawiającego 2026-12-23. Kalibracja na oko była niedokładna i nie uwzględniała dobiegu koła |
| D96 | Szkice zgodne z modelem 3D, z zębami i położeniami osi, bez wycięć kół i zatrzasków (`szkice.py`). Montaż dysków: patrząc z zewnątrz, po obu stronach od lewej otwór u góry, na dole, u góry, na dole (0/180/0/180° od pionu); koła pośrednie dowolnym zębem, oprócz środkowego (D97) | Życzenie zamawiającego 2026-12-23. Stronę względem strony ustawia program |
| D95 | (miejsce zmienione w D115) Dwa skille w `.claude/skills/`: `slicer-3mf` (używany przez ANT) i `freecad-skrypty` (biblioteka i zasady; model ANT zostaje przy własnych skryptach) | Decyzja zamawiającego 2026-12-23; do kopiowania do nowych projektów |
| D90 | Klucz w nagłówku `X-Key` (`API_KEY` w `config.py`), `/stop` bez klucza | Zatrzymać robota musi móc każdy |
| D78 | Wszystkie podłączenia i piny Pico w jednym pliku `podłączenia.md` | Życzenie zamawiającego 2026-12-23 |

## Kontrola 3D całego robota (2026-12-22)

Skrypty `kontrola_3d/`, uproszczony kadłub i prawdziwe części nóg, r = 7. Bez kolizji w 24 położeniach dysku (co 15°): nogi z kadłubem, dyskami i sąsiednią nogą.

- D57: przy ogniwach (X od −38,5 do 38,5) ścianka nad tacą leży na Y 18,75–21 zamiast 14–18, a środkowe górne wsporniki zaczynają się od niej. Ogniwa (2 × 18,5 = 37) nie mieszczą się między ściankami. Do uwzględnienia w etapie 6.
- Poprawiony błąd: w `noga_czesci.FCStd` szpikulec, zwrotnica i zatyczki nie miały położenia do druku (pliki STL były poprawne).
- Kontrola nie obejmuje zazębienia, przewodów i czujników Halla.

### Ustawianie chodu

- W obrębie strony: przestawienie zazębienia o 1 ząb = 15°.
- Lewa względem prawej: ustawia sterownik prędkością silników (wymaga czujników, D30).
- Ustawienie podstawowe: chód trójpodporowy, sąsiednie nogi przesunięte o 180° (12 zębów).

## Wyniki obliczeń (po zmianie kształtu szpikulca)

| Otwór r | Krok X | Skok Z | Wychylenie w obu osiach | Moment na dyskach* |
|---|---|---|---|---|
| 7 | 31 | 26 | ±19° | 53 Nmm |
| **8,03 (wybrany)** | **35** | **30** | **±22°** | **60 Nmm** |
| 9 | 38 | 33 | ±24° | 66 Nmm |

\* Suma dla całego robota, bez tarcia, przy założonej masie ok. 400 g.

- Tor stopy to elipsa, nie okrąg (r = 7: 31 × 26), bliższa okręgowi niż przed zmianą kształtu (36 × 26). Ramię w poziomie sięga stopy (47), a w pionie tylko końca belki (40).
- W chodzie trójpodporowym kadłub unosi się i opada o połowę skoku Z (r = 7: ok. 13).

## Silnik (wg wymiarówki, `silnik/`)

- Korpus 64,2 × 22,5 × 18,8; biała oś wychodzi z boku, prostopadle do długości, 11,2 od końca przekładni.
- Oś Ø5,4 z dwoma ścięciami do 3,6 na długości 7,9; kołnierz Ø7,2.
- Otwory montażowe 2 × Ø3, rozstaw 17,5, 31,8 od końca przekładni.
- 4,5 V, 90 ± 10 obr./min bez obciążenia, dopuszczalny moment 800 gf·cm (ok. 78 Nmm).
- Moment potrzebny na dyskach to ok. 53 Nmm bez tarcia (r = 7), czyli zapas tylko ok. 1,5×. Dlatego przyjęto D7: przełożenie silnik → dyski 2:1, zapas ok. 3×.

## Założenia do potwierdzenia

- **Silnik**: zdjęcie pokazuje wersję z jedną osią i bez uszka montażowego, a wymiarówka wersję z dwiema osiami i uszkiem (5 mm). Przyjęto jedną oś, bez uszka. Wysunięcie osi: opis 9,8, a z wymiaru całkowitego (37,6 − 18,8) / 2 = 9,4; do zmierzenia przed drukiem.
- **Sterownik silnika i przetwornica 5 V**: Pico nie zasili silnika bezpośrednio, potrzebny mostek H oraz przetwornica obniżająca. Konkretne moduły nie są wybrane, wymiary rezerw są założone.
- **Napięcie**: 2 ogniwa szeregowo to 7,4–8,4 V, a zalecane napięcie silnika to 4,5 V, więc trzeba ograniczyć PWM.
- **Wersja bez elementów niedrukowanych** rozumiana jest jako mechanika: bez śrub, łożysk i metalowych osi.
