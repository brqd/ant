"""Uruchamiac: freecadcmd 04_model_nogi/buduj.py. Tworzy noga_czesci.FCStd i stl/*.stl (polozenie do druku) i sprawdza kolizje."""
import sys, pathlib, math, itertools
D=pathlib.Path(r"T:\3DPrint\ant\04_model_nogi"); sys.path.insert(0,str(D)); sys.dont_write_bytecode=True
import czesci as C, FreeCAD as App, MeshPart
from FreeCAD import Vector as V, Placement, Rotation
ok=True
def chk(n,c,t=""):
    global ok; ok&=bool(c); print("OK " if c else "ZLE",n,t)
S={k:f().Solids[0] for k,(f,_,_) in C.CZESCI.items()}; PW=C.yaw_pin(True).Solids[0]     # PW: sworzen wcisniety, ramiona sciesnione
(D/"stl").mkdir(exist_ok=True); doc=App.newDocument("noga_czesci"); tot=0; x=0
for k,(f,n,(ax,an)) in C.CZESCI.items():
    sh=S[k]; chk(k,sh.isValid() and len(sh.Solids)==1,f"objetosc {sh.Volume/1000:.2f} cm3 x{n}"); tot+=sh.Volume*n
    p=sh.copy(); p.rotate(V(0,0,0),ax,an); b=p.optimalBoundingBox(False); p.translate(V(-b.XMin,-b.YMin,-b.ZMin)); b=p.optimalBoundingBox(False); print(f"    wymiary do druku {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f}")
    m=MeshPart.meshFromShape(Shape=p,LinearDeflection=.03,AngularDeflection=.2); chk("  siatka zamknieta",m.isSolid() and not m.hasNonManifolds()); m.write(str(D/"stl"/f"{k}.stl")); chk("  lezy na stole",abs(m.BoundBox.ZMin)<.01)
    for i in range(n):
        o=doc.addObject("Part::Feature",k if n==1 else f"{k}_{i+1}"); o.Shape=p; o.Placement=Placement(V(x+(i%2)*(b.XLength+4),(i//2)*(b.YLength+4),0),Rotation()).multiply(p.Placement); chk("  FCStd zgodny z STL",abs(o.Shape.optimalBoundingBox(False).ZMin)<.01 and abs(o.Shape.optimalBoundingBox(False).ZLength-b.ZLength)<.01) if i==0 else None
    x+=(b.XLength+4)*min(n,2)+6
print(f"noga: {tot/1000:.1f} cm3, pelna z PLA {tot/1000*1.24:.0f} g; 8 nog {tot/1000*1.24*8:.0f} g")
# kolizje w obrebie nogi dla kilku pochylen belek (bez skretu: noga skreca sie jako calosc)
def at(sh,pos,pit=0,flip=False,ax=None):
    q=sh.copy()
    if ax: q.rotate(V(0,0,0),*ax)
    q.rotate(V(0,0,0),V(1,0,0),math.degrees(pit)); q.translate(V(*pos)); return q
pm=math.atan(max(C.P["crank_holes"])/C.P["rod_len"])
for pit in(-pm,0,pm):
    y,z=C.L*math.cos(pit),C.L*math.sin(pit)
    A=dict(zwrotnica=S["zwrotnica"],dolna=at(S["belka_dolna_z_trzpieniem"],(0,0,0),pit),gorna=at(S["belka_gorna"],(0,0,C.s),pit),szpikulec=at(S["szpikulec"],(0,y,z)))
    for n,pos in(("sw_d_zwr",(0,0)),("sw_g_zwr",(0,C.s)),("sw_d_szp",(y,z)),("sw_g_szp",(y,z+C.s))):
        A[n]=at(S["sworzen_poziomy"],(-C.co,*pos)); A["zat_"+n]=at(S["zatyczka"],(C.co,*pos),ax=(V(0,0,1),180))
    A["pion_g"]=at(PW,(0,0,C.K1+C.YAW_LEN-C.Q["yaw_pin_in"]),ax=(V(0,1,0),90)); A["pion_d"]=at(PW,(0,0,C.K0-C.YAW_LEN+C.Q["yaw_pin_in"]),ax=(V(0,1,0),-90))
    bad=[(a,b,round(v,3)) for a,b in itertools.combinations(A,2) if A[a].BoundBox.intersect(A[b].BoundBox) and (v:=A[a].common(A[b]).Volume)>1e-3]
    chk(f"kolizje przy pochyleniu {math.degrees(pit):.0f} st.",not bad,str(bad))
    if pit==0: chk("odleglosci",True,f"belka-zwrotnica {A['dolna'].distToShape(A['zwrotnica'])[0]:.2f}, belka-szpikulec {A['dolna'].distToShape(A['szpikulec'])[0]:.2f}, koniec trzpienia {-A['dolna'].BoundBox.YMin:.2f}, stopa-szczyt {A['szpikulec'].BoundBox.ZLength:.2f}")
doc.recompute(); doc.saveAs(str(D/"noga_czesci.FCStd")); print("WYNIK","OK" if ok else "BLAD")
