"""Ksztalt szpikulca (czlon 1): obrys z dwoch lukow kolowych, konce zaokraglone promieniem tip_r.
Uklad: (y na zewnatrz, z w gore) wzgledem dolnego sworznia; sworznie w (0,0) i (0,beam_spacing)."""
import json, pathlib, numpy as np
P=json.loads((pathlib.Path(__file__).parent.parent/"params.json").read_text(encoding="utf-8"))
s,H,r,W,B=P["beam_spacing"],P["hip_z"],P["tip_r"],P["spike_w"],P["spike_bow"]; a=np.radians(P["spike_tilt"]); TOP=H*P["spike_top_ratio"]
e=np.array([-np.sin(a),np.cos(a)]); n=np.array([np.cos(a),np.sin(a)])      # wzdluz cieciwy w gore, na zewnatrz
c=(H+s+TOP-2*r)/np.cos(a)                                                  # cieciwa miedzy srodkami zaokraglen
def circ(v0,vm):
    """okrag przez (0,v0),(c/2,vm),(c,v0): srodek, promien"""
    h=vm-v0; R=(c*c/4+h*h)/(2*h); return np.array([c/2,vm-R]),R
def _tangent(sign):
    """luk styczny do obu kol koncowych, w srodku cieciwy na B +- W/2"""
    vm=B+sign*W/2; C=(c*c/4+vm*vm-r*r)/(2*(vm-sign*r)); return np.array([c/2,vm-C]),C   # |C-konce| = R - sign*r
CO,RO=_tangent(1); CI,RI=_tangent(-1)
def _local(k=80):
    A=[np.array([0,0.]),np.array([c,0.])]
    def ang(C,p): d=p-C; return np.arctan2(d[1],d[0])
    fo=np.linspace(ang(CO,A[1]),ang(CO,A[0]),k); fi=np.linspace(ang(CI,A[0]),ang(CI,A[1]),k)
    o=CO+RO*np.c_[np.cos(fo),np.sin(fo)]; i=CI+RI*np.c_[np.cos(fi),np.sin(fi)]   # o: gora->stopa, i: stopa->gora
    # zaokraglenia: od konca luku zewnetrznego do wewnetrznego (przez czubek)
    b0,b1=fo[-1],fi[0]+np.pi; e0=np.linspace(b0,b0+(b1-b0)%(2*np.pi),16)
    t0,t1=fi[-1]+np.pi,fo[0]; e1=np.linspace(t0,t0+(t1-t0)%(2*np.pi),16)
    cap=lambda q,f:q+r*np.c_[np.cos(f),np.sin(f)]
    return np.vstack([o,cap(A[0],e0),i,cap(A[1],e1)])
def _place():
    """polozenie w poziomie: rowna grubosc scianki wokol obu sworzni"""
    Q=_local(3000); base=Q[:,:1]*e+Q[:,1:]*n; base=base-[0,base[:,1].min()+H]
    best=max((min(np.linalg.norm(base+[y,0]-q,axis=1).min() for q in((0,0),(0,s))),y) for y in np.arange(-25,25,.1) if (lambda O:np.interp(0,O[:3000][::-1,1],O[:3000][::-1,0])>0 and np.interp(0,O[3016:6016,1],O[3016:6016,0])<0)(base+[y,0]))
    Q0=np.array([0,0.]); return np.array([best[1],-(Q[:,:1]*e+Q[:,1:]*n)[:,1].min()-H]),best[0]
ORG,EDGE=_place()
to=lambda q:ORG+np.atleast_2d(q)[:,:1]*e+np.atleast_2d(q)[:,1:]*n
def outline(k=80): return to(_local(k))
F=ORG-[0,r]; FOOT_Y=F[0]; T=to([[c,0]])[0]                                  # najnizszy punkt stopy, srodek szczytu
def axis(t): t=np.atleast_1d(np.asarray(t,float)); return to(np.c_[t*c,4*B*t*(1-t)])
if __name__=="__main__":
    O=outline(); print("stopa y",round(FOOT_Y,1),"szczyt",T.round(1),"promienie lukow",round(RO,1),round(RI,1),"min",O.min(0).round(1),"max",O.max(0).round(1),"scianka przy sworzniu",round(EDGE-P["pin_d"]/2,2))
