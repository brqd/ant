"""freecadcmd eksport_step.py; ZAD=nogi albo kadlub. Zapisuje STEP w polozeniu do druku i porownuje je z plikami STL.
Bryly powstaja z tych samych skryptow co STL (04_model_nogi/czesci.py, 06_model_platformy/platforma.py)."""
import sys, os, pathlib; sys.dont_write_bytecode=True
D=pathlib.Path(r"T:\3DPrint\ant"); W=D/"09_step_do_druku"; zad=os.environ["ZAD"]
kat=D/("04_model_nogi" if zad=="nogi" else "06_model_platformy"); sys.path.insert(0,str(kat))
import Part, Mesh
from FreeCAD import Vector as V
if zad=="nogi":
    import czesci as C
    S={k:(f().Solids[0],n*8,o) for k,(f,n,o) in C.CZESCI.items()}
    s,_,o=S["sworzen_pionowy"]; S["sworzen_pionowy"]=(s,38,o)          # 16 w nogach + 22 w kadlubie
else:
    import platforma as Q
    B=Q.bryly(); S={k:(B[k],n,o) for k,(_,n,o) in Q.DRUK.items() if k!="sworzen_pionowy"}
WSTRZYMANE={"zebnik"}                                                   # czeka na pomiar osi silnika
ok=True
for k,(s,n,(ax,an)) in S.items():
    p=s.copy(); p.rotate(V(0,0,0),ax,an); b=p.optimalBoundingBox(False); p.translate(V(-b.XMin,-b.YMin,-b.ZMin))
    f=(W/"wstrzymane" if k in WSTRZYMANE else W)/f"{k}_x{n}.step"; p.exportStep(str(f))
    r=Part.Shape(); r.read(str(f)); b=r.optimalBoundingBox(False); m=Mesh.Mesh(str(kat/"stl"/f"{k}.stl")); c=m.BoundBox
    db=max(abs(getattr(b,a)-getattr(c,a)) for a in("XMin","XMax","YMin","YMax","ZMin","ZMax")); dv=abs(r.Volume-m.Volume)/r.Volume*100
    g=r.isValid() and len(r.Solids)==1 and abs(b.ZMin)<.01 and db<.05 and dv<1 and abs(r.Volume-s.Volume)<1e-3*s.Volume; ok&=g
    print("OK " if g else "ZLE",f"WYNIK {f.name}: {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f}, bryl {len(r.Solids)}, roznica od STL: wymiar {db:.3f} mm, objetosc {dv:.2f} %")
print("WYNIK",zad,"OK" if ok else "BLAD")
