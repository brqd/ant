"""Statyczny przechyl kadluba: plaszczyzna oparcia = 3 stopy, na ktorych robot stoi (srodek ciezkosci w trojkacie).
Zalozenia: ruch powolny, twarde plaskie podloze, stopy punktowe."""
import numpy as np
from itertools import combinations
from kinematyka import P, foot
px=P["hip_pitch_x"]; COM=np.array([-3.,0.])
def feet(R,L,ph,r):
    A=[]
    for sg,base in((-1,R),(1,L)):
        for h,p in zip((-px,0,px),ph): x,y,z,*_=foot(r,base+p); A.append((h+x,sg*y,z))
    return np.array(A)
def rest(A):
    best=None
    for c in combinations(range(6),3):
        p=A[list(c)]; n=np.cross(p[1]-p[0],p[2]-p[0])
        if abs(n[2])<1e-6: continue
        n=n/n[2]
        if ((A-p[0])@n).min()<-1e-6: continue
        q=p[:,:2]-COM; s=[q[i][0]*q[(i+1)%3][1]-q[i][1]*q[(i+1)%3][0] for i in range(3)]
        if min(s)>=-1e-6 or max(s)<=1e-6: best=(np.degrees(np.arctan(n[0])),np.degrees(np.arctan(n[1])),p[0][2]+(n[0]*(p[0][0]-COM[0])+n[1]*(p[0][1]-COM[1])))
    return best
def run(fR,fL,ph,r=P["crank_r"]):
    o=np.array([v for t in np.linspace(0,2*np.pi,240,endpoint=False)+.003 if (v:=rest(feet(fR(t),fL(t),ph,r)))])
    return np.abs(o[:,0]).max(),np.abs(o[:,1]).max(),np.ptp(o[:,2])
if __name__=="__main__":
    pi=np.pi; T3=(0,pi,0); W=(0,2*pi/3,4*pi/3)
    for nm,ph in(("fazy strony 0/180/0 (obecnie)",T3),("fazy strony 0/120/240",W)):
        print(nm)
        for o in(180,170,150,120,90,60,30,0): print(f"  L-P={o:3d}: przod-tyl {run(lambda t:t,lambda t:t+np.radians(o),ph)[0]:4.1f}  boki {run(lambda t:t,lambda t:t+np.radians(o),ph)[1]:4.1f}  gora-dol {run(lambda t:t,lambda t:t+np.radians(o),ph)[2]:4.1f}")
    print("obrot w miejscu, strony przeciwbieznie, L=-P:",np.round(run(lambda t:t,lambda t:-t,T3),1)," a przy L=-P+90:",np.round(run(lambda t:t,lambda t:-t+pi/2,T3),1))
    for r in P["crank_holes"]: print("r",r,"rozjazd do 90:",np.round(run(lambda t:t,lambda t:t+pi/2,T3,r),1),"0:",np.round(run(lambda t:t,lambda t:t,T3,r),1))
