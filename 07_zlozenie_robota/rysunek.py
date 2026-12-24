"""rysunek.py png|gif <calosc.npz>: widok calego robota i animacja chodu (jazda do przodu, strony przesuniete o 180 st.)"""
import sys, pathlib; sys.dont_write_bytecode=True
H=pathlib.Path(__file__).parent; sys.path[:0]=[str(H.parent/"04_model_nogi"),str(H.parent/"01_szkic_nogi")]
import numpy as np, podglad as G
from matplotlib.colors import to_rgb
from kinematyka import foot, P
KOL=dict(scianka="#d8d8d8",poklad="#b9c7d6",taca="#b9c7d6",przod_czujnika="#b9c7d6",rozporka="#b9c7d6",dysk="#f0cf90",kolo_posrednie="#bfe0b0",zebnik="#e87070",os_kola="#8c8c8c",zaslepka="#555555",sworzen_pionowy="#777777",silnik="#ffe14d",sruby_m3="#777777",hall="#cc2222",pico="#1b8f5a",sterownik="#c86bd0",przetwornica="#f0a040",koszyk1="#444444",koszyk2="#444444",ogniwo1="#6aa6e8",ogniwo2="#6aa6e8",hc_sr04="#3d7fc0",wylacznik="#d03030",oprawka="#333333",szpikulec="#ef9f86",belka_dolna_z_trzpieniem="#4fb45e",belka_gorna="#a9dcab",zwrotnica="#9dc0e6",sworzen_poziomy="#777777",zatyczka="#555555")
N=24; PH=2*np.pi*np.arange(N+1)/N
def ruch():
    """przesuniecie kadluba miedzy klatkami: stopy na ziemi stoja w miejscu"""
    x=[foot(P["crank_r"],p)[0] for p in PH]; y=[foot(P["crank_r"],p+np.pi)[0] for p in PH]; s=[0]
    for i in range(N,0,-1): g=x if np.sin((PH[i]+PH[i-1])/2)>0 else y; s.append(s[-1]-(g[i-1]-g[i]))
    return np.array(s)      # indeks = numer klatki przy malejacym kacie
def scena(D,i,droga=0,krok=30):
    T=[];C=[]
    for k,M in zip(D["k"],D["M"][i%N]): t=D["m_"+str(k)]@M[:3,:3].T+M[:3,3]; T.append(t); C+=[to_rgb(KOL[str(k)])]*len(t)
    z=min(t[:,:,2].min() for t in T)-.05; X0,X1,Y=-190,200,125; e=np.arange(np.floor((X0+droga)/krok),np.ceil((X1+droga)/krok)+1)
    for q in e:      # pasy podlogi co 'krok' mm
        a,b=np.clip([q*krok-droga,(q+1)*krok-droga],X0,X1)
        if b-a<.01: continue
        p=[np.array(v,float) for v in((a,-Y,z),(b,-Y,z),(b,Y,z),(a,Y,z))]; T.append(np.array([[p[0],p[1],p[2]],[p[0],p[2],p[3]]])); C+=[to_rgb("#e9e6df" if int(q)%2 else "#cfcabd")]*2
    return np.concatenate(T)-[0,0,z],C
def klatka(a):
    D=np.load(a[0]); n=a[1]; s=ruch(); kr=s[-1]/2     # dwa pasy na obrot: animacja zapetla sie bez skoku
    t,c=scena(D,-n,s[n],kr/1); m=np.array([[[x,y,z],[x+.01,y,z],[x,y+.01,z]] for x in(-191,201) for y in(-126,126) for z in(-1,145)]); im,_=G.render(np.concatenate([t,m]),c+[(1,1,1)]*len(m),130,24,2.1); return (np.clip(im,0,1)*255).astype("uint8")
if __name__=="__main__":
    if sys.argv[1]=="png":
        import matplotlib.pyplot as plt
        D=np.load(sys.argv[2]); fig,ax=plt.subplots(1,2,figsize=(26,10))
        for a,(az,t) in zip(ax,((130,"od przodu"),(-50,"od tyłu"))): im,_=G.render(*scena(D,4),az,24,5); a.imshow(im,interpolation="antialiased"); a.axis("off"); a.set_title(t,fontsize=17)
        fig.suptitle("ANT: model złożeniowy całego robota (272 × 199 × 145 mm)",fontsize=20); plt.tight_layout(); plt.savefig(H/"ANT.png",dpi=72)
    else:
        from multiprocessing import Pool; from PIL import Image
        with Pool(6) as p: F=[Image.fromarray(x) for x in p.map(klatka,[(sys.argv[2],n) for n in range(N)])]
        F[0].save(H/"ANT_chod.gif",save_all=True,append_images=F[1:],duration=90,loop=0); w,h=F[0].size; A=Image.new("RGB",(w*2,h*2)); [A.paste(F[q],((i%2)*w,(i//2)*h)) for i,q in enumerate((0,6,12,18))]; A.save(sys.argv[3]); print("gif",w,h,"droga na obrot",round(ruch()[-1],1))
