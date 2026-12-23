---
name: slicer-3mf
description: Przygotowuje projekty 3MF dla Anycubic Slicer Next i drukarki Anycubic Kobra X - podział na obiekty i stoły, ustawienia druku osobno dla każdej części, próbne cięcie bez okna. Używaj, gdy użytkownik prosi o pliki do druku, plik 3MF, ułożenie części na stołach, parametry druku (obrysy, wypełnienie, podpory, obrzeże) albo o czas i zużycie filamentu.
---

# Projekty 3MF dla Anycubic Slicer Next

Ścieżki `scripts/…` są względem folderu tego skilla.

## Kolejność pracy

1. Potrzebne są pliki STL (binarne, mm), już obrócone do druku. Generator ich nie obraca, poza obrotem o 90° na stole.
2. Napisz opis `projekty.json` w projekcie użytkownika.
3. `python scripts/projekt3mf.py sciezka/projekty.json` zapisuje pliki 3MF obok opisu (wymaga `numpy`).
4. `bash scripts/probne_ciecie.sh plik.3mf …` tnie je bez okna i podaje czas, filament i ostrzeżenia. Rób to zawsze przed oddaniem plików; to tylko kontrola, właściwe cięcie robi użytkownik w slicerze.
5. Podaj użytkownikowi stoły, czasy, zużycie i ustawienia. Po ponownym wygenerowaniu musi otworzyć pliki od nowa.

## Opis

```json
{
 "czesci": {
  "sworzen": {"stl": "stl/sworzen.stl", "rodzaj": "pelne"},
  "pokrywa": {"stl": "stl/pokrywa.stl", "rodzaj": "zwykle", "brzeg": true, "podpory": true, "inne": {"seam_position": "back"}}
 },
 "projekty": {
  "1_proba": [{"sworzen": 3}, {"pokrywa": 1}]
 }
}
```

- `projekty`: nazwa pliku → lista stołów → część i liczba sztuk. Układ na stole robi się sam; komunikat „nie miesci sie” oznacza, że trzeba podzielić stół.
- `brzeg`: obrzeże 5 mm. `podpory`: drzewkowe, tylko od stołu, próg 15°.
- `inne`: dowolne ustawienia slicera (nazwy jak w kodzie OrcaSlicer). `profil` na górnym poziomie: inny plik profilu.

| `rodzaj` | Obrysy | Wypełnienie | Do czego |
|---|---|---|---|
| `pelne` | 4 | 100% | sworznie, osie, zatrzaski, małe części |
| `mocne` | 4 | 40% gyroid | koła zębate, dźwignie, części pod obciążeniem |
| `zwykle` | 3 | 25% gyroid | obudowy, płyty |

Dno i góra są zawsze tak grube jak ściany boczne (8 warstw przy 4 obrysach, 6 przy 3, dla warstwy 0,2). To życzenie użytkownika, nie zmieniaj tego bez pytania.

## Zasady

- Zacznij od małego projektu próbnego: na pierwszym stole tylko to, co sprawdza luzy (kilkanaście–kilkadziesiąt minut druku). Resztę drukować po próbie.
- Drobnych części daj kilka zapasowych. Części wstrzymanych nie dodawaj do żadnego stołu.
- Wysokie i wąskie części: `brzeg`. Nie dawaj obrzeża częściom ze szczeliną (zatrzaski), bo wypełni ją w pierwszej warstwie.
- Ostrzeżenie `floating cantilever`: coś zaczyna się w powietrzu. Obróć część albo włącz `podpory`.

## Profil i pułapki

- `ustawienia_kobra_x.json`: Kobra X, dysza 0,4, warstwa 0,2, 4 miejsca na filament, wszystkie PLA. Części używają pierwszego. Zapisany przez Slicer Next 2.0.0.7.
- Inna drukarka, dysza lub materiał: w slicerze zapisz dowolny projekt z właściwym profilem i wyjmij z niego `Metadata/project_settings.config` (3MF to ZIP). Stół inny niż 260 × 260 wymaga też zmiany `STOL` w skrypcie.
- Nazwy stołów muszą zostać puste: z nazwą slicer uruchomiony z wiersza poleceń się wysypuje. W oknie można je dopisać ręcznie.
- Obiekty, części i elementy `build` muszą mieć `p:UUID` tak jak w plikach zapisanych przez slicer.
- Po aktualizacji slicera powtórz próbne cięcie, zanim oddasz pliki.

Format nie ma oficjalnego opisu. Rozstrzyga kod `github.com/ANYCUBIC-3D/AnycubicSlicerNext`: `src/libslic3r/Format/bbs_3mf.cpp` (zapis), `src/slic3r/GUI/PartPlate.cpp` (układ stołów), `src/libslic3r/PrintConfig.cpp` (nazwy i wartości ustawień). Znaczenie ustawień: orcaslicer.com/wiki.
