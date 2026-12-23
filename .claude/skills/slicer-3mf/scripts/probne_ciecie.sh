#!/usr/bin/env bash
# Probne ciecie projektow 3MF w Anycubic Slicer Next, bez okna (Git Bash). Uzycie: bash probne_ciecie.sh plik.3mf [plik2.3mf ...]
# Wypisuje czas i filament kazdego stolu oraz ostrzezenia. G-code zostaje w folderze tymczasowym, konfiguracja uzytkownika nie jest ruszana.
export X="${SLICER:-/c/Program Files/AnycubicSlicerNext/AnycubicSlicerNext.exe}"; [ -f "$X" ] || { echo "BLAD: brak slicera: $X"; exit 1; }
T=$(mktemp -d); export W=$(cygpath -m "$T"); R=0
tnij(){ local f n; f=$(cygpath -m "$(realpath "$1")"); n=$(basename "$1" .3mf); timeout 280 "$X" --datadir "$W/dane_$n" --slice 0 --debug 2 --outputdir "$W/$n" "$f" >"$W/$n.log" 2>&1; echo $? >"$W/$n.kod"; }
export -f tnij; printf '%s\0' "$@" | xargs -0 -P 4 -I{} bash -c 'tnij "$1"' _ {} 2>/dev/null
for a in "$@"; do n=$(basename "$a" .3mf); k=$(cat "$W/$n.kod"); s=$(ls "$W/$n"/plate_*.gcode 2>/dev/null | wc -l); if [ "$k" = 0 ] && [ "$s" -gt 0 ]; then echo "OK   $n, stolow $s"; else echo "BLAD $n: kod $k, stolow $s, log $W/$n.log"; R=1; fi
 for g in "$W/$n"/plate_*.gcode; do [ -f "$g" ] && echo "     $(basename "$g" .gcode): $(grep -m1 -oE 'estimated printing time[^=]*= .*' "$g" | sed 's/.*= //'), $(grep -m1 -E 'filament used \[g\]' "$g" | sed 's/.*= //;s/,.*//') g"; done
 grep -hoE "NON_CRITICAL.*" "$W/$n.log" | sort -u | sed 's/^/     OSTRZEZENIE /'; done; exit $R
