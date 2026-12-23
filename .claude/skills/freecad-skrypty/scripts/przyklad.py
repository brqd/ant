"""Przyklad i test biblioteki: dwie plytki laczone zatrzaskiem oraz os z kryza. bash fc.sh przyklad.py; pliki trafiaja do folderu tymczasowego."""
import sys, pathlib, tempfile; sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import bryly as B
T=pathlib.Path(tempfile.gettempdir())/"freecad_przyklad"; d,L=6,17.2
druk=B.zatrzask(d,L,10,2); wc=B.zatrzask(d,L,10,2,wcisniety=True)
scianka=B.box(0,4,-10,10,-10,10).cut(B.walec(d+B.WCISK,-1,5)); blok=B.box(4,22,-6,6,-6,6).cut(B.gniazdo(d,L,3))
ok=all([B.eksport("sworzen_zatrzask",druk,T/"stl",T/"step",sztuk=2),B.eksport("scianka",scianka,T/"stl",T/"step",B.Y,90),B.eksport("blok",blok,T/"stl",T/"step",B.Y,-90),B.eksport("os",B.sworzen(4,12.1,5.8,1.2),T/"stl",T/"step")])
k=B.kolizje(dict(sworzen=wc,scianka=scianka,blok=blok)); trzyma=B.ustaw(wc,(-.3,0,0)).common(blok).Volume; wcisk=druk.common(blok).Volume; e,F=B.odksztalcenie(d,L)
print("WYNIK kolizje po wcisnieciu",k,"; wysuniety o 0,3 zaczepia o",round(trzyma,2),"mm3; docisk rozchylonych ramion",round(wcisk,2),"mm3"); print(f"WYNIK odksztalcenie {e:.2f} %, wciskanie {F:.0f} N")
print("WYNIK","OK" if ok and not k and trzyma>.1 and wcisk>.1 and e<2 else "BLAD",T)
