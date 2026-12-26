#!/usr/bin/env bash
# Przebudowa i kontrola robota ANT (Git Bash). Uzycie: bash przebuduj.sh model|kontrola|ruch|rysunki|gif|step|3mf|program|blender
# Kolejnosc po zmianie wymiarow: model, potem kontrola, ruch i program, na koncu rysunki, gif, step i 3mf.
set -u; cd "$(dirname "$0")"; export FC="/c/Program Files/FreeCAD 26.3/bin/freecadcmd.exe" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export R="$(cygpath -m "${TEMP:-/tmp}")/ant_robot"; mkdir -p "$R"      # siatki i bryly posrednie, mozna skasowac
fc(){ # fc <skrypt> <ZAD> <plik siatek>
  local log="$R/log_$(basename "$1" .py)_$2.txt"
  ZAD="$2" SIATKI="$R/$3" timeout 280 "$FC" "$1" </dev/null >"$log" 2>&1
  grep -aE "WYNIK|ZLE|BLAD|xception|Traceback|[A-Za-z]+Error|   r=" "$log" | grep -avE "Step File|OCCT" || echo "BLAD: $1 $2 bez wyniku, patrz $log"; }
export -f fc
P6=06_model_platformy; P7=07_zlozenie_robota; r=$(python -c "import json;print(json.load(open('params.json',encoding='utf-8'))['crank_r'])")
case "${1:-}" in
 model) fc 04_model_nogi/buduj.py model noga.npz & fc $P6/buduj.py model plat.npz & fc 05_zlozenie_nogi/zlozenie.py model noga.npz & wait
        fc $P7/robot_calosc.py model plat.npz;;
 kontrola) python $P7/kontrola_faz.py "$R/calosc.npz" & for z in statyka0 statyka1 statyka2 zeby0 zeby1 zeby2 zeby3; do fc $P6/buduj.py $z plat.npz & done; fc $P7/robot_calosc.py luz$r plat.npz & for z in 0 1 2; do fc 05_zlozenie_nogi/zlozenie.py $r,$z noga.npz & done; wait;;
 ruch) printf "%s\n" $(seq 0 11) | xargs -P 12 -I{} bash -c "fc $P7/robot_calosc.py $r,{} plat.npz" | tee "$R/ruch.txt"; echo "bez kolizji: $(grep -c 'kolizje {}' "$R/ruch.txt") z 12";;
 rysunki) python dlugosci_kabli.py; python schemat_polaczen.py & python uklad_tasm.py & python szkice.py "$R/calosc.npz" & for w in zlozenie rozstrzelony czesci; do python $P6/rysunek.py $w "$R/plat.npz" & done; python $P6/przekroj_osi.py & python $P6/zatrzask.py & python 04_model_nogi/podglad.py &
        for w in png gif; do python 05_zlozenie_nogi/rysunek.py $w "$R/noga.npz" "$R/k1.png" & done; python $P7/rysunek.py png "$R/calosc.npz" & wait;;
 gif) python $P7/rysunek.py gif "$R/calosc.npz" "$R/k2.png";;
 step) for z in nogi kadlub; do fc 09_step_do_druku/eksport_step.py $z x & done; wait;;
 3mf) python ../.claude/skills/slicer-3mf/scripts/projekt3mf.py 10_druk_3mf/projekty.json;;
 blender) SIATKI="$R/blender.npz" timeout 200 "$FC" 11_wizualizacja/siatki.py </dev/null 2>&1 | grep -aE "WYNIK|rror"; shift      # opcjonalnie nazwy ujec: przod tyl naped gora
        timeout 580 "${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup -P 11_wizualizacja/scena.py -- "$R" gotowe "$@" 2>&1 | grep -aE "WYNIK|Traceback|Error:";;
 program) (cd 08_program; python test/test_chod.py & python test/test_zadania.py & python test/test_skala.py & python test/test_api.py & wait);;
 *) sed -n 2,3p "$0"; exit 1;;
esac
rm -rf 0[1-9]*/__pycache__ 1[01]*/__pycache__ kontrola_3d/__pycache__; rm -f 0[4-7]*/*.FCBak
