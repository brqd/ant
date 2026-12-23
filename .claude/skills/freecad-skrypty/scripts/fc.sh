#!/usr/bin/env bash
# Skrypt FreeCAD bez okna (Git Bash). Uzycie: bash fc.sh skrypt.py [zadanie]; zadanie trafia do zmiennej ZAD. Kod 1, gdy byl blad.
FC="${FREECADCMD:-$(ls -d "/c/Program Files"/FreeCAD*/bin/freecadcmd.exe 2>/dev/null | sort -V | tail -1)}"; [ -f "$FC" ] || { echo "BLAD: brak freecadcmd.exe"; exit 1; }
L=$(mktemp); cd "$(dirname "$1")" || exit 1; [ -d __pycache__ ] || trap 'rm -rf __pycache__' EXIT       # stdin z /dev/null, bo inaczej FreeCAD czeka na polecenia; kodu wyjscia FreeCAD nie mozna uzyc
PYTHONDONTWRITEBYTECODE=1 ZAD="${2:-model}" timeout "${LIMIT:-280}" "$FC" "$(cygpath -w "$PWD/$(basename "$1")")" </dev/null >"$L" 2>&1
grep -aE "WYNIK|ZLE|BLAD|xception|Traceback|[A-Za-z]+Error" "$L" | grep -avE "Step File|OCCT"
if ! grep -aq WYNIK "$L" || grep -aqE "ZLE|BLAD|Traceback|[A-Za-z]+Error" "$L"; then echo "BLAD: $1 ${2:-model}, pelny log: $(cygpath -m "$L")"; exit 1; fi; rm -f "$L"
