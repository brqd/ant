"""Bryly i kontrole do skryptow FreeCAD (Part). Sworznie leza wzdluz x: leb w x<0, trzon od 0 do L, splaszczenie od dolu do druku na lezaco.
Luzy WCISK i LUZ sa na srednicy i pozostaja zalozeniem, dopoki nie potwierdzi ich probny wydruk."""
import math, itertools, pathlib, Part, Mesh, MeshPart
from FreeCAD import Vector as V, Placement, Rotation
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1); WCISK=.1; LUZ=.4
ZATRZASK=dict(szczelina=1.2,od=4.5,stopien=.25,rozchyl=.1,skos=.8,stozek=3.8,koniec=1.6,zwezenie=.7)      # stozek: poczatek zgrubienia liczony od konca sworznia
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def walec(d,a,b,os=X,p=(0,0,0)): return Part.makeCylinder(d/2,b-a,V(*p)+V(os)*a,os)
def polacz(a,*b): return a.fuse(list(b)).removeSplitter() if b else a
def sworzen(d,L,leb_d,leb_h,plasko=None,fazka=.4):
    """zwykly sworzen albo os z kryza; plasko: odleglosc splaszczenia od osi"""
    f=d*.42 if plasko is None else plasko; r=polacz(walec(leb_d,-leb_h,0),walec(d,0,L-fazka),Part.makeCone(d/2,d/2-fazka,fazka,V(L-fazka,0,0),X)); return r.cut(box(-leb_h-1,L+1,-leb_d,leb_d,-leb_d,-f)).removeSplitter()
def _ramie(d,L,f,sg,roz,N):
    r=d/2; w=N["szczelina"]/2; x0=N["od"]+w; xa=L-N["stozek"]; xb=xa+N["skos"]; xt=L-N["koniec"]; hb=N["stopien"]+WCISK/2; sp=lambda x:roz*(x-x0)/(xb-x0)
    def drut(x,o,k=1.):
        q=lambda y,z:V(x,sg*(w+(y-w)*k+o),z*k); yf=math.sqrt(r*r-f*f); zt=math.sqrt(r*r-w*w); a,b=-math.asin(f/r),math.acos(w/r); m=(a+b)/2
        return Part.Wire([Part.makeLine(q(w,-f),q(yf,-f)),Part.Arc(q(yf,-f),q(r*math.cos(m),r*math.sin(m)),q(w,zt)).toShape(),Part.makeLine(q(w,zt),q(w,-f))])
    s=[drut(x0,0),drut(xa,sp(xa)),drut(xb,hb+sp(xb)),drut(xt,hb+sp(xt)),drut(L,hb+sp(L),N["zwezenie"])]; c=[Part.makeLoft([a,b],True,True) for a,b in zip(s,s[1:])]; return c[0].fuse(c[1:])
def zatrzask(d,L,leb_d,leb_h,wcisniety=False,plasko=None,**n):
    """sworzen rozciety w zatrzask; do druku ramiona rozchylone, wcisniety=True: ksztalt w otworze, do zlozen i kontroli"""
    N={**ZATRZASK,**n}; f=d*5/12 if plasko is None else plasko; w=N["szczelina"]/2; x0=N["od"]+w; assert L-N["stozek"]>x0+4,"za krotki na zatrzask"
    s=walec(d,0,x0).cut([box(x0,L,-w,w,-d,d),Part.makeCylinder(w,2*d,V(x0,0,-d),Z)]).cut(box(-9,x0+1,-d,d,-2*d,-f)); h=walec(leb_d,-leb_h,0).cut(box(-leb_h-1,1,-leb_d,leb_d,-leb_d,-f))
    return s.fuse([h]+[_ramie(d,L,f,q,0 if wcisniety else N["rozchyl"],N) for q in(1,-1)]).removeSplitter()
def gniazdo(d,L,x0,zapas=.2,**n):
    """bryla do wyciecia: otwor na zatrzask w ukladzie sworznia, od x0 do L+zapas"""
    N={**ZATRZASK,**n}; r=(d+WCISK)/2; e=N["stopien"]; xb=L-N["stozek"]+N["skos"]; xa=xb-N["skos"]*e/(e+WCISK/2); return polacz(walec(2*r,x0,xa),Part.makeCone(r,r+e,xb-xa,V(xa,0,0),X),walec(2*(r+e),xb,L+zapas))
def odksztalcenie(d,L,modul=2500.,tarcie=.3,**n):
    """przyblizenie belkowe: odksztalcenie ramion przy wciskaniu [%] i sila wciskania [N]; PLA jednorazowo do ok. 2 %"""
    N={**ZATRZASK,**n}; w=N["szczelina"]/2; r=d/2; k=200; P=[((i+.5)*r/k,(j+.5)*r/k-r) for i in range(k) for j in range(2*k)]; P=[(y,z) for y,z in P if y>w and y*y+z*z<r*r and z>-d*5/12]; dA=(r/k)**2
    yc=sum(y for y,_ in P)/len(P); I=sum((y-yc)**2 for y,_ in P)*dA; l=L-N["stozek"]+N["skos"]-N["od"]-w; u=N["stopien"]+N["rozchyl"]; F=3*modul*I*u/l**3; t=math.tan(math.radians(25)); return 300*max(r-yc,yc-w)*u/l**2,2*F*(t+tarcie)/(1-tarcie*t)
def ustaw(s,poz=(0,0,0),os=Z,kat=0): q=s.copy(); q.Placement=Placement(V(*poz),Rotation(os,kat)).multiply(q.Placement); return q
def kolizje(czesci,prog=.01):
    """czesci: {nazwa: bryla w zlozeniu}; pary o wspolnej objetosci wiekszej niz prog [mm3]"""
    return [(a,b,round(v,3)) for a,b in itertools.combinations(czesci,2) if czesci[a].BoundBox.intersect(czesci[b].BoundBox) and (v:=czesci[a].common(czesci[b]).Volume)>prog]
def odstep(a,b): return a.distToShape(b)[0]
def eksport(nazwa,s,kat_stl,kat_step=None,os=X,kat=0,pole=260,sztuk=None):
    """obraca do druku, stawia na stole, zapisuje STL i STEP i porownuje je; True, gdy wszystko sie zgadza"""
    p=s.copy(); p.rotate(V(0,0,0),os,kat); b=p.optimalBoundingBox(False); p.translate(V(-b.XMin,-b.YMin,-b.ZMin)); b=p.optimalBoundingBox(False); m=MeshPart.meshFromShape(Shape=p,LinearDeflection=.03,AngularDeflection=.2)
    pathlib.Path(kat_stl).mkdir(parents=True,exist_ok=True); m.write(str(pathlib.Path(kat_stl)/f"{nazwa}.stl")); ok=p.isValid() and len(p.Solids)==1 and m.isSolid() and not m.hasNonManifolds() and max(b.XLength,b.YLength,b.ZLength)<=pole and abs(m.Volume-p.Volume)<.01*p.Volume
    if kat_step:
        pathlib.Path(kat_step).mkdir(parents=True,exist_ok=True); f=pathlib.Path(kat_step)/(f"{nazwa}_x{sztuk}.step" if sztuk else f"{nazwa}.step"); p.exportStep(str(f)); r=Part.Shape(); r.read(str(f)); c=r.optimalBoundingBox(False)
        ok&=len(r.Solids)==1 and abs(r.Volume-p.Volume)<1e-3*p.Volume and max(abs(c.XLength-b.XLength),abs(c.YLength-b.YLength),abs(c.ZLength-b.ZLength))<.05
    print("\n"+("OK " if ok else "ZLE"),f"WYNIK {nazwa}: {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f} mm, {p.Volume/1000:.2f} cm3"); return ok
