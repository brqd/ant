"""Zlozenie jednej nogi. freecadcmd zlozenie.py; zmienna ZAD: model (FCStd i siatki do podgladu) albo r,czesc: promien otworu z params.json i czesc 0..2 (kontrola ruchu dla otworu r)."""
import sys, os, math, itertools, pathlib; sys.dont_write_bytecode=True
A=pathlib.Path(r"T:\3DPrint\ant"); sys.path[:0]=[str(A/"kontrola_3d"),str(A/"04_model_nogi"),str(A/"01_szkic_nogi")]
import numpy as np, robot as R, FreeCAD as App, MeshPart
from FreeCAD import Vector as V, Placement as Pl, Rotation as Ro
C,P,Q,B=R.C,R.P,R.Q,R.B; O=V(0,0,0); X,Z=V(1,0,0),V(0,0,1)
def uklad(phi,r):
    """nazwa: (bryla, polozenie). Poczatek: os robota, dysk w x=0."""
    *_,yaw,pit=R.foot(r,phi); y,z=C.L*math.cos(pit),C.L*math.sin(pit); G=Pl(V(0,45,70),Ro(Z,-math.degrees(yaw))); T=Ro(X,math.degrees(pit)); e=C.YAW_LEN-Q["yaw_pin_in"]
    o={"zwrotnica":("zwrotnica",Pl()),"belka_dolna_z_trzpieniem":("belka_dolna_z_trzpieniem",Pl(O,T)),"belka_gorna":("belka_gorna",Pl(V(0,0,C.s),T)),"szpikulec":("szpikulec",Pl(V(0,y,z),Ro()))}
    for n,p in(("zwrotnica_dol",(0,0)),("zwrotnica_gora",(0,C.s)),("szpikulec_dol",(y,z)),("szpikulec_gora",(y,z+C.s))): o["sworzen_"+n]=("sworzen_poziomy",Pl(V(-C.co,*p),T)); o["zatyczka_"+n]=("zatyczka",Pl(V(C.co,*p),Ro(Z,180)))
    o["sworzen_pionowy_gora"]=("sworzen_pionowy",Pl(V(0,0,C.K1+e),Ro(V(0,1,0),90))); o["sworzen_pionowy_dol"]=("sworzen_pionowy",Pl(V(0,0,C.K0-e),Ro(V(0,1,0),-90)))
    return {k:(s,G.multiply(p)) for k,(s,p) in o.items()}
def scianka():
    w=C.box(-24,24,14,18,B["z_bot"],B["br_top"][1])
    for a,b in(B["br_bot"],B["br_top"]): w=w.fuse(C.box(-8,8,18,53,a,b)).cut(R.zcyl(P["yaw_pin_d"]+P["fit"]["loose"],a-1,b+1,0,45))
    return w.fuse(R.ycyl(11,6,14,0,70)).cut(R.ycyl(7.4,0,20,0,70)).removeSplitter()
def dysk(phi,r): return R.disc(0,phi-math.radians({q:a for q,a in zip(P["crank_holes"],(0,120,240))}[r]),False)
zad=os.environ.get("ZAD","model"); W=scianka()
if zad=="model":
    phi=math.pi/2; doc=App.newDocument("noga_zlozenie"); g=doc.addObject("App::Part","noga"); t=doc.addObject("App::Part","otoczenie")
    for k,(s,p) in uklad(phi,P["crank_r"]).items(): o=doc.addObject("Part::Feature",k); o.Shape=R.S[s]; o.Placement=p; g.addObject(o)
    for k,s in(("dysk_uproszczony",dysk(phi,P["crank_r"])),("scianka_fragment",W)): o=doc.addObject("Part::Feature",k); o.Shape=s; t.addObject(o)
    doc.recompute(); doc.saveAs(str(A/"05_zlozenie_nogi"/"noga_zlozenie.FCStd"))
    me=lambda s:np.array([f.Points for f in MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.25).Facets]); D={"m_"+k:me(s) for k,s in R.S.items()}; D["m_dysk"]=me(dysk(0,P["crank_r"])); D["m_scianka"]=me(W)
    N=24; U=[uklad(2*math.pi*i/N,P["crank_r"]) for i in range(N)]; D["nazwy"]=np.array(list(U[0])); D["bryly"]=np.array([s for s,_ in U[0].values()]); D["M"]=np.array([[np.array(p.Matrix.A).reshape(4,4) for _,p in u.values()] for u in U]); np.savez(os.environ["SIATKI"],**D); print("WYNIK model",len(U[0]),"czesci")
else:
    r,cz=zad.split(","); r=float(r); bad=[]; m={}      # r,czesc: co trzecie z 24 polozen
    for i in range(int(cz),24,3):
        ph=2*math.pi*i/24; S={k:R.S[s].copy() for k,(s,_) in uklad(ph,r).items()}
        for k,(_,p) in uklad(ph,r).items(): S[k].Placement=p
        S["dysk"]=dysk(ph,r); S["scianka"]=W
        for a,b in itertools.combinations(S,2):
            if S[a].BoundBox.intersect(S[b].BoundBox) and (v:=S[a].common(S[b]).Volume)>.005: bad.append((i*15,a,b,round(v,3)))
        for a,b in(("belka_dolna_z_trzpieniem","dysk"),("belka_dolna_z_trzpieniem","scianka"),("belka_gorna","scianka"),("belka_dolna_z_trzpieniem","zwrotnica"),("belka_gorna","szpikulec"),("belka_dolna_z_trzpieniem","belka_gorna"),("zwrotnica","scianka"),("sworzen_pionowy_gora","scianka")): m[a,b]=min(m.get((a,b),99),S[a].distToShape(S[b])[0])
    print(f"WYNIK r={r} czesc {cz} kolizje: {bad}\n"+"\n".join(f"   r={r} {a} / {b}: {v:.2f}" for (a,b),v in m.items()))
