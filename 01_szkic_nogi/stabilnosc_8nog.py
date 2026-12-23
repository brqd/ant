"""Porownanie 3 i 4 par nog: przechyl dla dowolnego przesuniecia faz lewa/prawa."""
import numpy as np
from itertools import combinations
from kinematyka import P, foot
def run(xs,ph,fL,r,com=(0.,0.),N=120):
    pts=[]; miss=0; marg=[]
    for t in np.linspace(0,2*np.pi,N,endpoint=False)+.003:
        A=[]
        for sg,b in((-1,t),(1,fL(t))):
            for h,p in zip(xs,ph): x,y,z,*_=foot(r,b+p); A.append((h+x,sg*y,z))
        A=np.array(A); best=None
        for c in combinations(range(len(A)),3):
            p=A[list(c)]; n=np.cross(p[1]-p[0],p[2]-p[0])
            if abs(n[2])<1e-6: continue
            n=n/n[2]
            if ((A-p[0])@n).min()<-1e-6: continue
            q=p[:,:2]-com; s=[q[i][0]*q[(i+1)%3][1]-q[i][1]*q[(i+1)%3][0] for i in range(3)]
            if min(s)>=-1e-6 or max(s)<=1e-6: best=n,p
        if best is None: miss+=1; continue
        n,p=best; con=A[((A-p[0])@n)<.05]; pts.append((np.degrees(np.arctan(n[0])),np.degrees(np.arctan(n[1]))))
        # zapas przod/tyl: rzut wielokata podparcia na linie y=0
        X=[u[0]+(v[0]-u[0])*(-u[1])/(v[1]-u[1]) for u,v in combinations(con,2) if u[1]*v[1]<0]
        marg.append(min(max(X)-com[0],com[0]-min(X)) if X else 0)
    o=np.abs(pts); return o[:,0].max(),o[:,1].max(),min(marg),miss
if __name__=="__main__":
    pi=np.pi; r=P["crank_r"]
    for nm,xs,ph in(("3 pary, rozstaw 72",(-72,0,72),(0,pi,0)),("4 pary, rozstaw 72, fazy 0/180/0/180",(-108,-36,36,108),(0,pi,0,pi)),("4 pary, rozstaw 51, fazy 0/180/0/180",(-76.5,-25.5,25.5,76.5),(0,pi,0,pi)),("4 pary, rozstaw 51, fazy 0/90/180/270",(-76.5,-25.5,25.5,76.5),(0,pi/2,pi,1.5*pi))):
        print(nm)
        for o in(180,150,90,45,0):
            v=run(xs,ph,lambda t:t+np.radians(o),r); print(f"  L-P={o:3d}: przod-tyl {v[0]:4.1f} boki {v[1]:4.1f} zapas srodka ciezkosci przod/tyl {v[2]:5.1f} mm (brak podparcia: {v[3]})")
