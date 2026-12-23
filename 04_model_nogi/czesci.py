"""Bryly czesci nogi (FreeCAD Part). Uklad: x wzdluz robota, y na zewnatrz, z w gore; poczatek w sworzniu/osi czesci.
Wymiary wylacznie z params.json."""
import sys, pathlib, math
sys.dont_write_bytecode=True
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"01_szkic_nogi"))
import numpy as np, Part, szpikulec as Z
from FreeCAD import Vector as V
P=Z.P; Q=P["leg"]; T=P["fit"]; B=P["body"]
H=P["beam_h"]/2; L=P["beam_len"]; s=P["beam_spacing"]; ci=Q["mid_t"]/2+Q["gap"]; co=ci+Q["cheek_t"]; hy,hz=P["hip_y"],P["hip_z"]
RL=math.hypot(P["crank_r"],P["rod_len"])+P["rod_over"]          # koniec trzpienia od osi nogi
K0,K1=B["br_bot"][1]+1-hz,B["br_top"][0]-1-hz                   # zwrotnica: dol, gora
YAW_LEN=B["br_top"][1]-(B["br_top"][0]-1)+Q["yaw_pin_in"]+T["yaw_axial"]       # trzon sworznia pionowego
X,Yv,Zv=V(1,0,0),V(0,1,0),V(0,0,1)
def box(x0,x1,y0,y1,z0,z1): return Part.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def xcyl(d,x0,x1,y=0,z=0): return Part.makeCylinder(d/2,x1-x0,V(x0,y,z),X)
def cheeks(y0,round0):
    r=None
    for a,b in((ci,co),(-co,-ci)):
        c=box(a,b,y0,L,-H,H).fuse(xcyl(2*H,a,b,L))
        if round0: c=c.fuse(xcyl(2*H,a,b,0))
        r=c if r is None else r.fuse(c)
    return r
def beam(low):
    b0,b1=Q["bridge"]; m0,m1=Q["midbar"]
    r=cheeks(-b1 if low else 0,not low).fuse(box(-co,co,m0,m1,-H,H))
    if low:
        rr=P["rod_d"]/2; ye=-(RL-rr)
        r=r.fuse(box(-co,co,-b1,-b0,-H,H)).fuse(Part.makeCylinder(rr,-ye-b0-1,V(0,ye,0),Yv)).fuse(Part.makeSphere(rr,V(0,ye,0)))
    for y in(0,L): r=r.cut(xcyl(P["pin_d"]+T["press"],-co-1,co+1,y))
    return r.removeSplitter()
def knuckle():
    k=Q["knuckle_depth"]/2; t=Q["mid_t"]/2; r=box(-t,t,-k,k,K0,K1); h=Q["yaw_pin_in"]
    for z,a in((K1-h+YAW_LEN,90),(K0+h-YAW_LEN,-90)):            # gniazda zatrzaskow od gory i od dolu
        g=gniazdo(YAW_LEN-h,YAW_LEN); g.rotate(V(0,0,0),Yv,a); g.translate(V(0,0,z)); r=r.cut(g)
    for z in(0,s): r=r.cut(xcyl(P["pin_d"]+T["loose"],-t-1,t+1,0,z))
    e=[e for e in r.Edges if abs(e.Length-(K1-K0))<1e-6]
    return r.makeChamfer(1,e)                                    # sciecia naroznikow pionowych
def spike():
    q=lambda u:V(-Q["mid_t"]/2,*map(float,Z.to([u])[0])); A=lambda C,R,a:np.array(C)+R*np.array([math.cos(a),math.sin(a)])
    ang=lambda C,p:math.atan2(p[1]-C[1],p[0]-C[0]); c0,c1=np.zeros(2),np.array([Z.c,0]); E=[]
    def arc(C,R,a,b): E.append(Part.Arc(q(A(C,R,a)),q(A(C,R,(a+b)/2)),q(A(C,R,b))).toShape())
    o1,o0,i0,i1=ang(Z.CO,c1),ang(Z.CO,c0),ang(Z.CI,c0),ang(Z.CI,c1)
    arc(Z.CO,Z.RO,o1,o0); a=i0+math.pi; arc(c0,Z.r,o0,o0+(a-o0)%(2*math.pi)); arc(Z.CI,Z.RI,i0,i1); a=i1+math.pi; arc(c1,Z.r,a,a+(o1-a)%(2*math.pi))
    r=Part.Face(Part.Wire(Part.__sortEdges__(E))).extrude(V(Q["mid_t"],0,0))
    r=r.makeChamfer(.8,[e for f in r.Faces if abs(abs(f.normalAt(0,0).x)-1)<1e-6 for e in f.Edges])
    for z in(0,s): r=r.cut(xcyl(P["pin_d"]+T["loose"],-9,9,0,z))
    return r
def _pin(d,ln,hd,ht,flat):
    """leb w x<0, trzon 0..ln wzdluz x; splaszczenie od dolu do druku na lezaco"""
    c=T["chamfer"]; r=xcyl(hd,-ht,0).fuse(xcyl(d,0,ln-c)).fuse(Part.makeCone(d/2,d/2-c,c,V(ln-c,0,0),X))
    return r.cut(box(-ht-1,ln+1,-hd,hd,-hd,-flat)).removeSplitter()
def pin():
    r=_pin(P["pin_d"],2*co-.1,Q["pin_head_d"],Q["pin_head_t"],T["pin_flat"])
    return r.cut(xcyl(T["cap_peg_d"]+T["press"],2*co-.1-T["cap_peg_len"]-.5,2*co+1))
def _ramie(sg,roz):
    """jedno ramie zatrzasku (sg=+1 lub -1, strona y): polowka walca odsunieta na zewnatrz w miejscu zgrubienia"""
    N=P["snap"]; r=P["yaw_pin_d"]/2; f=T["yaw_pin_flat"]; w=N["slit_w"]/2; x0=N["slit_x"]+w; xa=N["ramp_x"]; xb=xa+N["ramp_len"]; xt=YAW_LEN-N["tip_len"]; hb=N["step"]+T["press"]/2
    sp=lambda x:roz*(x-x0)/(xb-x0)
    def wire(x,d,k=1.):
        q=lambda y,z:V(x,sg*(w+(y-w)*k+d),z*k); yf=math.sqrt(r*r-f*f); zt=math.sqrt(r*r-w*w); a0,a1=-math.asin(f/r),math.acos(w/r); m=(a0+a1)/2
        return Part.Wire([Part.makeLine(q(w,-f),q(yf,-f)),Part.Arc(q(yf,-f),q(r*math.cos(m),r*math.sin(m)),q(w,zt)).toShape(),Part.makeLine(q(w,zt),q(w,-f))])
    s=[wire(x0,0),wire(xa,sp(xa)),wire(xb,hb+sp(xb)),wire(xt,hb+sp(xt)),wire(YAW_LEN,hb+sp(YAW_LEN),N["tip_scale"])]
    c=[Part.makeLoft([a,b],True,True) for a,b in zip(s,s[1:])]; return c[0].fuse(c[1:])
def yaw_pin(wcisniety=False):
    """sworzen pionowy = lacznik kadluba, koniec rozciety w zatrzask. Do druku ramiona rozchylone; wcisniety=True: ksztalt w otworze (do zlozen i kontroli)"""
    N=P["snap"]; r=P["yaw_pin_d"]/2; w=N["slit_w"]/2; x0=N["slit_x"]+w
    s=xcyl(2*r,0,x0).cut([box(x0,YAW_LEN,-w,w,-9,9),Part.makeCylinder(w,18,V(x0,0,-9),Zv)]).cut(box(-9,x0+1,-9,9,-9,-T["yaw_pin_flat"]))
    h=xcyl(Q["yaw_pin_head_d"],-Q["yaw_pin_head_t"],0).cut(box(-9,1,-9,9,-9,-T["yaw_pin_flat"]))
    return s.fuse([h]+[_ramie(q,0 if wcisniety else N["splay"]) for q in(1,-1)]).removeSplitter()
def gniazdo(x0,x1):
    """otwor zatrzasku w ukladzie sworznia (x od spodu lba): walec, stozek zgodny ze zgrubieniem, szersza komora do dna"""
    N=P["snap"]; r=(P["yaw_pin_d"]+T["press"])/2; e=N["step"]; xb=N["ramp_x"]+N["ramp_len"]; xa=xb-N["ramp_len"]*e/(e+T["press"]/2)
    return xcyl(2*r,x0,xa).fuse([Part.makeCone(r,r+e,xb-xa,V(xa,0,0),X),xcyl(2*(r+e),xb,x1)]).removeSplitter()
def cap():
    """krazek w x<0, czop 0..len"""
    n=T["cap_peg_len"]; d=T["cap_peg_d"]; return xcyl(Q["pin_head_d"],-Q["pin_head_t"],0).fuse(xcyl(d,0,n-.3)).fuse(Part.makeCone(d/2,d/2-.3,.3,V(n-.3,0,0),X)).removeSplitter()
# nazwa: (funkcja, sztuk na noge, obrot do druku [os, kat])
CZESCI={"szpikulec":(spike,1,(Yv,-90)),"belka_gorna":(lambda:beam(False),1,(X,0)),"belka_dolna_z_trzpieniem":(lambda:beam(True),1,(X,0)),
 "zwrotnica":(knuckle,1,(Yv,-90)),"sworzen_poziomy":(pin,4,(X,0)),"zatyczka":(cap,4,(Yv,-90)),"sworzen_pionowy":(yaw_pin,2,(X,0))}
