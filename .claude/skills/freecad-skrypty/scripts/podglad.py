"""Podglad czesci z plikow STL jako jeden PNG (rzut aksonometryczny). python podglad.py wynik.png a.stl b.stl ...   Wymaga numpy i matplotlib."""
import sys, math, pathlib, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
def stl(plik):
    b=pathlib.Path(plik).read_bytes(); return np.frombuffer(b[84:],dtype=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")]))["v"].reshape(-1,3,3).astype(float)
def render(T,col,az=-35,el=35,px=12):
    a,e=np.radians([az,el]); r=np.array([np.cos(a),np.sin(a),0]); f=np.array([-np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),-np.sin(e)]); u=np.cross(r,f)
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; Q=np.stack([T@r,T@u,T@f],-1); lo=Q.reshape(-1,3).min(0)-1; hi=Q.reshape(-1,3).max(0)+1
    W,Hh=((hi-lo)[:2]*px).astype(int); zb=np.full((Hh,W),np.inf); im=np.ones((Hh,W,3)); idn=np.zeros((Hh,W,3)); L=r*-.35+u*.75-f*.55; L/=np.linalg.norm(L)
    cs=[to_rgb(col)]*len(T) if isinstance(col,str) else col
    for q,n,cc in zip(Q,N,cs):
        if n@f>=0: continue
        p=(q[:,:2]-lo[:2])*px; x0,y0=np.maximum(np.floor(p.min(0)).astype(int),0); x1,y1=np.ceil(p.max(0)).astype(int)+1; X,Y=np.meshgrid(np.arange(x0,min(x1,W))+.5,np.arange(y0,min(y1,Hh))+.5)
        d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9: continue
        b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d; c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d; z=q[0,2]+b*(q[1,2]-q[0,2])+c*(q[2,2]-q[0,2])
        S=(slice(y0,y0+X.shape[0]),slice(x0,x0+X.shape[1])); m=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1+1e-6)&(z<zb[S]); zb[S]=np.where(m,z,zb[S]); im[S][m]=np.array(cc)*(.35+.65*max(0,n@L)); idn[S][m]=n
    # krawedzie: skok glebokosci lub normalnej
    zz=np.where(np.isinf(zb),1e3,zb); E=np.zeros((Hh,W),bool)
    for ax in(0,1): E|=(np.abs(np.roll(zz,1,ax)-zz)>max(.6,5/px))|((np.roll(idn,1,ax)*idn).sum(-1)<.8)&(zz<1e3)&(np.roll(zz,1,ax)<1e3)
    im[E]=im[E]*.25
    return im[::-1],lambda p:((np.dot(p,r)-lo[0])*px,Hh-(np.dot(p,u)-lo[1])*px)     # obraz, rzut punktu 3D na piksele
if __name__=="__main__":
    F=sys.argv[2:]; k=min(4,len(F)); w=math.ceil(len(F)/k); fig,ax=plt.subplots(w,k,figsize=(5.5*k,4.5*w),squeeze=False)
    for a in ax.flat: a.axis("off")
    for a,f in zip(ax.flat,F):
        T=stl(f); q=np.ptp(T.reshape(-1,3),axis=0); im,_=render(T,"#a9c4e0",px=min(32,700/np.linalg.norm(q))); a.imshow(im,interpolation="antialiased"); a.set_title(f"{pathlib.Path(f).stem}\n{q[0]:.1f} × {q[1]:.1f} × {q[2]:.1f} mm",fontsize=13)
    plt.tight_layout(); plt.savefig(sys.argv[1],dpi=80); print("WYNIK",sys.argv[1],len(F),"czesci")
