"""kontrola_faz.py <calosc.npz>: czy ZERO_LEFT / ZERO_RIGHT w programie zgadzaja sie z modelem 3D.
Liczy ze zlozenia, w jakiej kolejnosci magnesy mijaja czujnik przy jezdzie do przodu i ile obrotu dzieli magnes 0 od najnizszego polozenia przedniej stopy."""
import sys, json, pathlib; sys.dont_write_bytecode=True; A=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(A/"08_program/pico"))
import numpy as np, config as C
P=json.loads((A/"params.json").read_text(encoding="utf-8")); F=P["platform"]; D=np.load(sys.argv[1]); n=[str(x) for x in D["n"]]; M=D["M"]; N=len(M); hz=P["hip_z"]
kat=lambda T,v:np.degrees(np.arctan2((T[:3,:3]@v)[2],(T[:3,:3]@v)[0])); w180=lambda a:(a+180)%360-180; w=lambda d:np.array([np.cos(np.radians(d)),0,np.sin(np.radians(d))]); zle=0
for sd,zero,lx in(("L",C.ZERO_LEFT,1),("P",C.ZERO_RIGHT,-1)):
    k=n.index("kolo0_"+sd); f=n.index(f"noga_{sd}4szpikulec"); q=next(i for i,x in enumerate(n) if x.startswith("dysk") and x.endswith("_"+sd) and abs(M[0][i][0,3]-108)<.1); sens=0 if lx>0 else 180      # czujnik w osi x kola, 10 mm od jego srodka
    i0=int(np.argmin([M[i][f][2,3] for i in range(N)])); T=M[i0][k]; krok=w180(kat(M[(i0-1)%N][k],w(0))-kat(T,w(0)))      # do przodu = malejacy numer klatki
    s=np.sign(krok); do=sorted((((sens-kat(T,w(m)))*s)%360,m) for m in F["magnet_deg"])      # ile obrotu do minieciecia czujnika
    odst=[(do[(i+1)%3][0]-do[i][0])%360 for i in range(3)]; i=(int(np.argmax(odst))+1)%3; a=(360-do[i][0])%360      # magnes 0 programu: pierwszy po pustym miejscu
    up=w180(kat(T,w(F["mark"]["deg"]))-90); ot=w180(kat(M[i0][q],w(0))-90); ok=abs(w180(a-zero))<.1 and abs(up)<.1 and abs(ot)<.1 and abs(krok*s-360/N)<.1; zle+=not ok
    print("OK " if ok else "ZLE",f"WYNIK strona {sd}: przednia stopa najnizej przy kacie {a:.1f} (program {zero}), znak odchylony od gory o {abs(up):.1f}, otwor przedniego dysku o {abs(ot):.1f}")
sys.exit(zle)
