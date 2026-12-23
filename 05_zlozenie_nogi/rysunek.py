"""Podglad zlozenia: rysunek.py png|gif <plik siatek z zlozenie.py>"""
import sys, pathlib; sys.dont_write_bytecode=True
H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H.parent/"04_model_nogi"))
import numpy as np, podglad as G, matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
D=np.load(sys.argv[2]); NZ=[str(n) for n in D["nazwy"]]; BR=[str(n) for n in D["bryly"]]
KOL={"szpikulec":"#ef9f86","belka_dolna_z_trzpieniem":"#4fb45e","belka_gorna":"#a9dcab","zwrotnica":"#9dc0e6","sworzen_poziomy":"#8c8c8c","zatyczka":"#555555","sworzen_pionowy":"#8c8c8c"}
def scena(i,off=lambda n:(0,0,0),ctx=True):
    T=[];C=[]
    for n,b,M in zip(NZ,BR,D["M"][i]): t=D["m_"+b]@M[:3,:3].T+M[:3,3]+np.array(off(n)); T.append(t); C+=[to_rgb(KOL[b])]*len(t)
    if ctx:
        a=2*np.pi*i/len(D["M"]); R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]); d=(D["m_dysk"]-[0,0,70])@R.T+[0,0,70]
        for t,c in((d,"#f0cf90"),(D["m_scianka"],"#d8d8d8")): T.append(t); C+=[to_rgb(c)]*len(t)
    return np.concatenate(T),C
if sys.argv[1]=="png":
    fig,ax=plt.subplots(1,3,figsize=(25,11.5),gridspec_kw=dict(width_ratios=[1,1,1.35]))
    for a,i,t in((ax[0],6,"Noga na ziemi (trzpień u góry dysku)"),(ax[1],18,"Noga uniesiona (pół obrotu dalej)")): im,_=G.render(*scena(i),125,18,6); a.imshow(im,interpolation="antialiased"); a.set_title(t,fontsize=15); a.axis("off")
    def off(n):
        if n.startswith("sworzen_pion"): return (0,-48,28 if "gora" in n else -28)
        o=np.array([-30,0,0] if n.startswith("sworzen") else [22,0,0] if n.startswith("zatyczka") else [0,0,0],float)
        if n=="zwrotnica": o[1]=-48
        if n=="belka_gorna" or "_gora" in n: o[2]+=16
        if n=="szpikulec": o[1]+=45
        return o
    im,pr=G.render(*scena(0,off,False),125,18,7); a=ax[2]; a.imshow(im,interpolation="antialiased"); a.axis("off"); a.set_title("Widok rozstrzelony, cyfry = kolejność montażu",fontsize=15)
    M=dict(zip(NZ,D["M"][0])); c=lambda n:M[n][:3,3]+np.array(off(n))
    def lab(t,p,d): x,y=pr(p); a.annotate(t,(x,y),(x+d[0],y+d[1]),fontsize=12,ha="center",va="center",arrowprops=dict(arrowstyle="-",lw=1),bbox=dict(fc="w",ec="#888",pad=3))
    lab("zwrotnica",c("zwrotnica")+[0,0,-10],(130,60)); lab("1. belki na zwrotnicę",c("belka_gorna")+[0,20,0],(-30,-150)); lab("2. sworznie poziome",c("sworzen_zwrotnica_gora"),(60,-120)); lab("zatyczki",c("zatyczka_szpikulec_dol"),(-90,120)); lab("3. szpikulec między belki",c("szpikulec")+[0,0,-35],(170,60)); lab("4. trzpień do otworu w dysku,\nzwrotnica między wsporniki",M["belka_dolna_z_trzpieniem"][:3,3]+M["belka_dolna_z_trzpieniem"][:3,:3]@[0,-24,0],(-40,190)); lab("5. sworznie pionowe\nprzez wsporniki",c("sworzen_pionowy_gora"),(-10,-80))
    plt.tight_layout(); plt.savefig(H/"noga_zlozenie.png",dpi=72)
else:
    from PIL import Image
    S=[scena(i) for i in range(len(D["M"]))]; al=np.concatenate([t.reshape(-1,3) for t,_ in S]); lo,hi=al.min(0),al.max(0); e=.01; F=[]
    mk=np.array([[p,p+[e,0,0],p+[0,e,0]] for p in (np.array([x,y,z]) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2]))])   # stale ramy obrazu
    for t,c in S: im,_=G.render(np.concatenate([t,mk]),c+[(1,1,1)]*len(mk),125,18,3.2); F.append(Image.fromarray((np.clip(im,0,1)*255).astype("uint8")))
    F[0].save(H/"noga_ruch.gif",save_all=True,append_images=F[1:],duration=90,loop=0); F[0].save(sys.argv[3]); print(F[0].size,len(F))
