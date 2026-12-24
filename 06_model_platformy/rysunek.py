"""Podglad platformy: rysunek.py zlozenie|rozstrzelony|czesci <plik siatek>"""
import sys, pathlib; sys.dont_write_bytecode=True
H=pathlib.Path(__file__).parent; sys.path.insert(0,str(H.parent/"04_model_nogi"))
import numpy as np, podglad as G, matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
D=np.load(sys.argv[2]); N=[str(x) for x in D["n"]]; K=[str(x) for x in D["k"]]
KOL=dict(scianka="#d8d8d8",poklad="#b9c7d6",taca="#b9c7d6",przod_czujnika="#b9c7d6",rozporka="#b9c7d6",dysk="#f0cf90",kolo_posrednie="#bfe0b0",zebnik="#e87070",os_kola="#8c8c8c",zaslepka="#555555",sworzen_pionowy="#8c8c8c",silnik="#ffe14d",sruby_m3="#777777",hall="#cc2222",pico="#1b8f5a",sterownik="#c86bd0",przetwornica="#f0a040",koszyk1="#444444",koszyk2="#444444",ogniwo1="#6aa6e8",ogniwo2="#6aa6e8",hc_sr04="#3d7fc0",wylacznik="#d03030",oprawka="#333333")
def scena(off=lambda n,k:(0,0,0),tylko=lambda n:True):
    T=[];C=[]
    for n,k,M in zip(N,K,D["M"]):
        if tylko(n): t=D["m_"+k]@M[:3,:3].T+M[:3,3]+np.array(off(n,k),float); T.append(t); C+=[to_rgb(KOL[k])]*len(t)
    return np.concatenate(T),C
def poz(n): return D["M"][N.index(n)][:3,3]
def lab(a,pr,t,p,d): x,y=pr(np.array(p,float)); a.annotate(t,(x,y),(x+d[0],y+d[1]),fontsize=13,ha="center",va="center",arrowprops=dict(arrowstyle="-",lw=1.1),bbox=dict(fc="w",ec="#888",pad=3))
w=sys.argv[1]
if w=="zlozenie":
    fig,ax=plt.subplots(1,2,figsize=(24,11))
    for a,(az,t) in zip(ax,((125,"od przodu: czujnik odległości, silnik prawy"),(-50,"od tyłu: Pico z USB, silnik lewy"))): im,_=G.render(*scena(),az,28,6); a.imshow(im,interpolation="antialiased"); a.axis("off"); a.set_title(t,fontsize=16)
    fig.suptitle("ANT, etap 6: platforma z atrapami silników, Pico, ogniw i czujników",fontsize=19); plt.tight_layout(); plt.savefig(H/"platforma.png",dpi=72)
elif w=="rozstrzelony":
    def off(n,k):
        s=1 if n.endswith("_L") else -1 if n.endswith("_P") else 0; y=0; z=0; x=0
        if s:
            y={"scianka":75,"silnik":45,"sruby_m3":88,"hall":60,"dysk":125,"kolo_posrednie":125,"zebnik":125,"os_kola":145,"sworzen_pionowy":98}.get(k,0)
        else: x,z={"poklad":(0,0),"pico":(0,28),"sterownik":(0,28),"przetwornica":(0,28),"taca":(0,75),"koszyk1":(0,100),"koszyk2":(0,100),"ogniwo1":(0,135),"ogniwo2":(0,135),"przod_czujnika":(45,40),"hc_sr04":(80,40),"wylacznik":(45,0),"oprawka":(0,150)}.get(n,(0,-25))
        return (x,s*y,z)
    im,pr=G.render(*scena(off),125,38,5.5); fig,a=plt.subplots(figsize=(23,16)); a.imshow(im,interpolation="antialiased"); a.axis("off"); P=lambda n:poz(n)+np.array(off(n,K[N.index(n)]))
    lab(a,pr,"1. ścianka: wkleić czujnik Halla,\nprzykręcić silnik",P("scianka_L")+[-60,18,105],(330,-150)); lab(a,pr,"4. łączniki z zatrzaskiem, wciskane po kolei\nz zewnątrz (te same sworznie co w nodze)",P("lacznik7_L"),(150,-170)); lab(a,pr,"5. dyski, koła i zębnik, na końcu osie",P("dysk108_L")+[0,25,-15],(60,140)); lab(a,pr,"oś z kryzą: przez koło\nna wcisk do ścianki",P("os_k72_L"),(170,60)); lab(a,pr,"zębnik (śrubka w oś silnika)",P("zebnik_L")+[0,25,0],(130,130)); lab(a,pr,"2. pokład z elektroniką",[40,0,77],(-330,-250)); lab(a,pr,"2. taca z ogniwami",[-70,0,168],(150,-190)); lab(a,pr,"płytka czujnika HC-SR04",P("przod_czujnika")+[121,5,103],(-160,-190)); lab(a,pr,"rozpórki",P("rozporka1")+[0,0,30],(-120,150)); lab(a,pr,"3. druga ścianka: ta sama część,\nobrócona o 180°",P("scianka_P")+[36,-45,113],(-330,-60)); lab(a,pr,"silnik",P("silnik_P")+[100,0,40],(-90,110))
    a.set_title("Platforma rozstrzelona, cyfry = kolejność montażu",fontsize=19); plt.tight_layout(); plt.savefig(H/"platforma_rozstrzelona.png",dpi=72)
else:
    L=[("scianka","Ścianka, 2 szt.\n236 × 79 × 39",4),("poklad","Pokład, 1 szt.\n244 × 28 × 26",4),("taca","Taca ogniw, 1 szt.\n236 × 28 × 27",4),("przod_czujnika","Płytka czujnika, 1 szt.",12),("rozporka","Rozpórka, 2 szt.",16),("dysk","Dysk 24 zęby, 8 szt.\nszersze ramię z otworem trzpienia",16),("kolo_posrednie","Koło pośrednie 24 zęby, 6 szt.\nmagnesy na 3 z 4 ramion",16),("zebnik","Zębnik 12 zębów, 2 szt.",24),("os_kola","Oś z kryzą, 14 szt.\n(dyski i koła pośrednie)",32),("sworzen_pionowy","Łącznik z zatrzaskiem = sworzeń pionowy\n22 szt. (+16 w nogach)",24)]
    fig=plt.figure(figsize=(24,15)); g=fig.add_gridspec(3,12,height_ratios=[1.25,1,.8]); sl=[g[0,0:4],g[0,4:8],g[0,8:12],g[1,0:3],g[1,3:5],g[1,5:8],g[1,8:12],g[2,0:4],g[2,4:8],g[2,8:12]]
    for s,(n,t,px) in zip(sl,L):
        G.D=H; T=G.stl(n); a=fig.add_subplot(s); im,_=G.render(T,KOL[n],-35,38,px); a.imshow(im,interpolation="antialiased"); a.axis("off"); a.set_title(t,fontsize=14)
    fig.suptitle("Części platformy w położeniu do druku (każda w innej skali, wymiary w mm)",fontsize=19); plt.tight_layout(); plt.savefig(H/"czesci_platformy.png",dpi=72)
