"""freecadcmd buduj.py; ZAD=model (FCStd, STL, siatki), statyka0..statyka2, zeby albo ruch0..ruch11, zeby0..zeby3"""
import sys, os, math, itertools, pathlib; sys.dont_write_bytecode=True
D=pathlib.Path(r"T:\3DPrint\ant\06_model_platformy"); sys.path[:0]=[str(D),str(D.parent/"kontrola_3d")]
import platforma as Q, FreeCAD as App, MeshPart, numpy as np
from FreeCAD import Vector as V, Placement as Pl, Rotation as Ro
zad=os.environ.get("ZAD","model"); CP=pathlib.Path(os.environ["SIATKI"]).parent/"bryly"
if zad=="model":      # model tworzy bryly, pozostale zadania tylko je wczytuja
    S=Q.bryly(); CP.mkdir(exist_ok=True)
    for k,s in S.items(): s.exportBrep(str(CP/f"{k}.brep"))
else:
    S={}
    for k in [*Q.DRUK,"silnik","sruby_m3","hall","pico","sterownik","przetwornica","koszyk1","koszyk2","ogniwo1","ogniwo2","hc_sr04","wylacznik","oprawka"]: S[k]=Q.Part.Shape(); S[k].importBrep(str(CP/f"{k}.brep"))
def wst(phi=math.pi/2): 
    r={}
    for n,k,p in Q.zloz(phi): s=S[k].copy(); s.Placement=p.multiply(s.Placement); r[n]=s
    return r
def vol(a,b): return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0
if zad=="model":
    ok=True; tot=0
    for k,(f,n,(ax,an)) in Q.DRUK.items():
        s=S[k] if k!="sworzen_pionowy" else f().Solids[0]; p=s.copy(); p.rotate(V(0,0,0),ax,an); b=p.optimalBoundingBox(False); p.translate(V(-b.XMin,-b.YMin,-b.ZMin)); b=p.optimalBoundingBox(False); me=MeshPart.meshFromShape(Shape=p,LinearDeflection=.03,AngularDeflection=.2); me.write(str(D/"stl"/f"{k}.stl"))
        g=s.isValid() and len(s.Solids)==1 and me.isSolid() and not me.hasNonManifolds() and max(b.XLength,b.YLength)<260; ok&=g; tot+=0 if k=="sworzen_pionowy" else s.Volume*n; print("OK " if g else "ZLE",f"WYNIK {k} x{n}: {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f}, {s.Volume/1000:.2f} cm3, bryl {len(s.Solids)}")
    tot+=22*S["sworzen_pionowy"].Volume; print(f"WYNIK platforma {tot/1000:.0f} cm3, pelna PLA {tot/1000*1.24:.0f} g", "OK" if ok else "BLAD")
    doc=App.newDocument("platforma"); gr={n:doc.addObject("App::Part",n) for n in("drukowane","atrapy")}; A=Q.zloz()
    for n,k,p in A: o=doc.addObject("Part::Feature",n.replace("-","m")); o.Label=n; o.Shape=S[k]; o.Placement=p.multiply(S[k].Placement); gr["drukowane" if k in Q.DRUK else "atrapy"].addObject(o)
    doc.recompute(); doc.saveAs(str(D/"platforma.FCStd")); X={"m_"+k:np.array([f.Points for f in MeshPart.meshFromShape(Shape=s,LinearDeflection=.08,AngularDeflection=.3).Facets]) for k,s in S.items()}
    np.savez(os.environ["SIATKI"],n=np.array([a for a,_,_ in A]),k=np.array([k for _,k,_ in A]),M=np.array([np.array(p.Matrix.A).reshape(4,4) for _,_,p in A]),**X)
elif zad.startswith("statyka"):      # statyka0..statyka2: kazda co trzecia para czesci
    R=wst(); r=[(a,b,round(v,2)) for a,b in list(itertools.combinations(R,2))[int(zad[7:])::3] if (v:=vol(R[a],R[b]))>.01]; print("WYNIK",zad,"kolizje",r)
elif zad.startswith("zeby"):
    for i in range(int(zad[4:]),8,4):
        R=wst(math.radians(90+i*15/8)); K=[n for n in R if n.startswith(("dysk","kolo","zebnik"))]; r=[(a,b,round(v,3)) for a,b in itertools.combinations(K,2) if (v:=vol(R[a],R[b]))>.002]; d=min(R["dysk-108_L"].distToShape(R["kolo-72_L"])[0],9); e=R["zebnik_L"].distToShape(R["kolo-72_L"])[0]; print(f"WYNIK zeby faza {i}: kolizje {r}; szczelina dysk-kolo {d:.3f}, zebnik-kolo {e:.3f}")
else:
    import robot as Rb
    j=int(zad[4:]); bad={}
    for i in range(j,24,12):
        phi=math.radians(15*i); R=wst(phi)
        for right in(0,1):
            L={h:Rb.leg(h,phi+(0 if right else math.pi)+(0 if Q.hips.index(h)%2==0 else math.pi),right) for h in Q.hips}
            for h in Q.hips:
                for a,s in L[h].items():
                    for b,t in R.items():
                        v=vol(s,t)
                        if v>.01: bad.setdefault((a,b),[]).append((15*i,h,"LP"[right],round(v,2)))
            for h,k in zip(Q.hips,Q.hips[1:]):
                for a,s in L[h].items():
                    for b,t in L[k].items():
                        if vol(s,t)>.01: bad.setdefault(("noga",a,b),[]).append((15*i,h))
    print("WYNIK",zad,"kolizje",bad)
