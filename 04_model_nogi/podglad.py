"""Podglad PNG czesci z plikow STL (rzut aksonometryczny, bufor glebokosci)."""
import numpy as np, pathlib, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
D=pathlib.Path(__file__).parent
def stl(n):
    b=(D/"stl"/f"{n}.stl").read_bytes(); d=np.frombuffer(b[84:],dtype=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")])); return d["v"].reshape(-1,3,3).astype(float)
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
G=[("szpikulec","Szpikulec\n1 szt. na nogę, 115 × 32 × 9",  "#ef9f86",6),("belka_dolna_z_trzpieniem","Belka dolna z trzpieniem (jeden element)\n1 szt., 15,8 × 70 × 8","#4fb45e",10),("belka_gorna","Belka górna\n1 szt., 15,8 × 48 × 8","#a9dcab",12),("zwrotnica","Zwrotnica\n1 szt., 54 × 12 × 9","#9dc0e6",12),
 ("sworzen_poziomy","Sworzeń poziomy Ø4\n4 szt., spłaszczony od dołu do druku na leżąco","#a5a5a5",32),("zatyczka","Zatyczka sworznia\n4 szt.","#8a8a8a",40),("sworzen_pionowy","Sworzeń pionowy Ø6 z zatrzaskiem\n2 szt., wciskany w zwrotnicę","#a5a5a5",28)]
if __name__=="__main__":
    fig=plt.figure(figsize=(20,13)); g=fig.add_gridspec(2,12); sl=[g[0,0:5],g[0,5:9],g[0,9:12],g[1,0:4],g[1,4:7],g[1,7:9],g[1,9:12]]
    for s,(n,t,c,px) in zip(sl,G):
        a=fig.add_subplot(s); im,_=render(stl(n),c,az=-35 if n!="zatyczka" else 30,px=px); a.imshow(im,interpolation="antialiased"); a.set_title(t,fontsize=14); a.axis("off")
    fig.suptitle("ANT, etap 4: części jednej nogi w położeniu do druku (każda część w innej skali, wymiary w mm)",fontsize=17); plt.tight_layout(rect=(0,0,1,.96)); plt.savefig(D/"czesci_nogi.png",dpi=80)
