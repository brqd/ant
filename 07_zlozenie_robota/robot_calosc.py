"""freecadcmd; ZAD=model (FCStd, siatki, wymiary, srodek ciezkosci) albo r,j (kontrola ruchu: otwor r, polozenia j i j+12 z 24)"""
import sys, os, math, pathlib; sys.dont_write_bytecode=True
A=pathlib.Path(r"T:\3DPrint\ant"); sys.path[:0]=[str(A/"06_model_platformy"),str(A/"01_szkic_nogi")]
import platforma as Q, FreeCAD as App, numpy as np, MeshPart
from kinematyka import foot
from FreeCAD import Vector as V, Placement as Pl, Rotation as Ro
C=Q.C; P=Q.P; O=V(0,0,0); X,Z=V(1,0,0),V(0,0,1); HALF=Pl(O,Ro(Z,180)); zad=os.environ["ZAD"]
CP=pathlib.Path(os.environ["SIATKI"]).parent/"bryly"; S={}
for k in [*Q.DRUK,"silnik","sruby_m3","hall","pico","sterownik","przetwornica","koszyk1","koszyk2","ogniwo1","ogniwo2","hc_sr04","wylacznik","oprawka"]: S[k]=Q.Part.Shape(); S[k].importBrep(str(CP/f"{k}.brep"))
for k,(f,_,_) in C.CZESCI.items(): S[k]=f().Solids[0]
S["sworzen_pionowy"]=C.yaw_pin(True).Solids[0]      # w zlozeniu zatrzask jest wcisniety
def noga(h,phi,sd,r):
    """14 czesci jednej nogi; prawa strona = te same czesci obrocone o 180 st."""
    if sd=="P": h,phi=-h,math.pi-phi
    *_,yaw,pit=foot(r,phi); y,z=C.L*math.cos(pit),C.L*math.sin(pit); G=Pl(V(h,Q.hy,Q.hz),Ro(Z,-math.degrees(yaw))); T=Ro(X,math.degrees(pit)); e=C.YAW_LEN-P["leg"]["yaw_pin_in"]
    o=[("zwrotnica","zwrotnica",Pl()),("belka_dolna","belka_dolna_z_trzpieniem",Pl(O,T)),("belka_gorna","belka_gorna",Pl(V(0,0,C.s),T)),("szpikulec","szpikulec",Pl(V(0,y,z),Ro()))]
    for i,p in enumerate(((0,0),(0,C.s),(y,z),(y,z+C.s))): o+=[(f"sworzen{i}","sworzen_poziomy",Pl(V(-C.co,*p),T)),(f"zatyczka{i}","zatyczka",Pl(V(C.co,*p),Ro(Z,180)))]
    o+=[("pion_g","sworzen_pionowy",Pl(V(0,0,C.K1+e),Ro(V(0,1,0),90))),("pion_d","sworzen_pionowy",Pl(V(0,0,C.K0-e),Ro(V(0,1,0),-90)))]
    W=HALF if sd=="P" else Pl(); return [(n,k,W.multiply(G).multiply(p)) for n,k,p in o]
faza=lambda h,sd,phi:phi+(math.pi if sd=="L" else 0)+(math.pi if Q.hips.index(h)%2 else 0)
def calosc(phi,r=P["crank_r"]): return [("",*t) for t in Q.zloz(phi,r)]+[(f"noga_{sd}{i+1}",*t) for sd in "LP" for i,h in enumerate(Q.hips) for t in noga(h,faza(h,sd,phi),sd,r)]
def ust(k,p): s=S[k].copy(); s.Placement=p.multiply(s.Placement); return s
vol=lambda a,b:a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0
if zad=="model":
    doc=App.newDocument("ANT"); gr={}
    for g,n,k,p in calosc(math.pi/2):
        g=g or ("platforma" if k in Q.DRUK else "atrapy")
        if g not in gr: gr[g]=doc.addObject("App::Part",g)
        o=doc.addObject("Part::Feature",f"{g}_{n}".replace("-","m")); o.Label=f"{g} {n}"; o.Shape=S[k]; o.Placement=p.multiply(S[k].Placement); gr[g].addObject(o)
    doc.recompute(); doc.saveAs(str(A/"07_zlozenie_robota"/"ANT.FCStd")); print("WYNIK obiektow",sum(o.TypeId=="Part::Feature" for o in doc.Objects))
    N=24; F=[calosc(2*math.pi*i/N) for i in range(N)]
    me=lambda s,d,a:np.array([f.Points for f in MeshPart.meshFromShape(Shape=s,LinearDeflection=d,AngularDeflection=a).Facets]); D={"m_"+k:me(s,.25,.6) for k,s in S.items()}
    D.update(k=np.array([t[2] for t in F[0]]),n=np.array([t[0]+t[1] for t in F[0]]),M=np.array([[np.array(t[3].Matrix.A).reshape(4,4) for t in f] for f in F])); np.savez(str(pathlib.Path(os.environ["SIATKI"]).parent/"calosc.npz"),**D)
    pt={k:D["m_"+k].reshape(-1,3) for k in S}; lo=np.full(3,1e9); hi=-lo; h=[]
    for f,M in zip(F,D["M"]):
        zz=[]
        for t,m in zip(f,M): q=pt[t[2]]@m[:3,:3].T+m[:3,3]; lo=np.minimum(lo,q.min(0)); hi=np.maximum(hi,q.max(0)); zz.append((q[:,2].min(),q[:,2].max()))
        zz=np.array(zz); h.append(zz[:,1].max()-zz[:,0].min())
    print("WYNIK obrys w pelnym cyklu, dl x szer:",(hi-lo)[:2].round(1),"x od",lo[0].round(1),"do",hi[0].round(1),"; wysokosc od ziemi max",round(max(h),1))
    ZEW=dict(silnik=30,sruby_m3=6,hall=.2,pico=4,sterownik=5,przetwornica=5,koszyk1=12,koszyk2=12,ogniwo1=47,ogniwo2=47,hc_sr04=9,wylacznik=6,oprawka=6)   # g, masy przyjete
    for w in(1,.45):
        m=0; c=np.zeros(3)
        for t in F[0]: s=S[t[2]]; g=ZEW.get(t[2]) or s.Volume/1000*1.24*w; q=t[3].multVec(s.CenterOfGravity if s.ShapeType=="Solid" else s.BoundBox.Center); m+=g; c+=g*np.array(q)
        print(f"WYNIK masa {m:.0f} g przy {w*100:.0f}% materialu, srodek ciezkosci x,y,z",(c/m).round(1))
elif zad.startswith("luz"):
    r=float(zad[3:]); m={}
    for i in range(24):
        phi=math.radians(15*i); R={n:ust(k,p) for n,k,p in Q.zloz(phi,r) if n in("os_d108_P","dysk108_P")}
        L={n:ust(k,p) for n,k,p in noga(-108,faza(-108,"P",phi),"P",r)}
        for b,t in R.items(): m[b]=min(m.get(b,9),L["belka_dolna"].distToShape(t)[0])
    print(f"WYNIK r={r} najmniejszy odstep belki z trzpieniem od osi (kryzy) i dysku",{k:round(v,2) for k,v in m.items()})
else:
    r,j=zad.split(","); r,j=float(r),int(j); bad={}
    for i in(j,j+12):
        phi=math.radians(15*i); R=[(n,k,ust(k,p)) for n,k,p in Q.zloz(phi,r)]; WS=[x for x in R if x[1]=="scianka"]; IN=[x for x in R if x[1]!="scianka"]; wsp=[x for x in IN if not x[0].endswith(("_L","_P"))]
        L={sd:{h:[(n,ust(k,p)) for n,k,p in noga(h,faza(h,sd,phi),sd,r)] for h in Q.hips} for sd in "LP"}
        for sd in "LP":      # strony sa identyczne po obrocie o 180 st. (faza rowniez), wiec sciany i kola liczone dla prawej; elementy wspolne dla obu
            for h in Q.hips:
                box=Q.box(h-50,h+50,-70,70,0,130)
                cel=wsp+([(n,k,s.common(box)) for n,k,s in WS]+[x for x in IN if x[0].endswith(("_L","_P"))] if sd=="P" else [])
                for a,s in L[sd][h]:
                    for b,_,t in cel:
                        if (v:=vol(s,t))>.01: bad.setdefault((a,b),[]).append((15*i,h,sd,round(v,2)))
            if sd=="P":
                for h,g in zip(Q.hips,Q.hips[1:]):
                    for a,s in L[sd][h]:
                        for b,t in L[sd][g]:
                            if vol(s,t)>.01: bad.setdefault(("noga",a,b),[]).append((15*i,h))
    print(f"WYNIK r={r} polozenia {15*j},{15*j+180}: kolizje {bad}")
