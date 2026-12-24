"""Szkice ANT: osie, zazebienie, polozenia czesci, wymiary i katy otworow w dyskach. Pominiete tylko wyciecia kol i zatrzaski (sa na rysunkach modelu 3D).
Wymiary z params.json. Kontrola katow i osi z modelem 3D: python szkice.py <calosc.npz>"""
import sys, pathlib; sys.dont_write_bytecode=True
A=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(A/"01_szkic_nogi"))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, szpikulec as Z
from matplotlib.patches import Polygon, Circle, Rectangle
from kinematyka import P, foot
B,G,M,F,S,W,K,Q=[P[k] for k in("body","gear","motor","platform","sonar","switch","pico","leg")]
r,hy,hz,L,s,HL,m=P["crank_r"],P["hip_y"],P["hip_z"],P["beam_len"],P["beam_spacing"],B["half_len"],G["m"]; hips=(-108,-36,36,108); idl=(-72,0,72); Rk=m*G["z_disc"]/2; Rz=m*G["z_pinion"]/2
MA=np.radians(F["motor_angle"]); sx=72-(Rk+Rz)*np.sin(MA); sz=hz-(Rk+Rz)*np.cos(MA)      # os prawego silnika; lewy: -sx
yi,yo=B["wall_y"],B["wall_y"]+B["wall_t"]; g0,g1=22.5,27.5; dz=B["deck_z"]+B["deck_t"]; tz=B["tray_z"]+B["tray_t"]; ZG=foot(r,np.pi/2)[2]      # ZG: podloga
kat=lambda i,sd:90 if (i%2==0)==(sd=="P") else 270                                          # polozenie otworu, gdy tylna prawa noga stoi: 90 = gora
CD,CI,CZ,CO="#f3d9a4","#cfe3c5","#f29d9d","#c00000"; f1=lambda v:f"{v:.1f}".replace(".",",").replace(",0",""); f1s=lambda v:f1(v).replace("-","−")
def R(a,x0,x1,y0,y1,**k): a.add_patch(Rectangle((min(x0,x1),min(y0,y1)),abs(x1-x0),abs(y1-y0),**k))
def os_(a,x,y,q=5,**k): a.plot([x-q,x+q],[y,y],color=CO,lw=1.4,zorder=20,**k); a.plot([x,x],[y-q,y+q],color=CO,lw=1.4,zorder=20,**k)
def linia(a,x,y): a.plot(x,y,"-.",color=CO,lw=1.3,zorder=19)
def dimx(a,x0,x1,y,t,fr=None,d=1):
    a.annotate("",(x0,y),(x1,y),arrowprops=dict(arrowstyle="<->",shrinkA=0,shrinkB=0)); a.text((x0+x1)/2,y+d,t,ha="center",va="bottom",fontsize=12)
    if fr is not None: [a.plot([x,x],[fr,y],color="#aaa",lw=.6,zorder=0) for x in(x0,x1)]
def dimz(a,z0,z1,x,t,fr=None,d=1.2):
    a.annotate("",(x,z0),(x,z1),arrowprops=dict(arrowstyle="<->",shrinkA=0,shrinkB=0)); a.text(x+d,(z0+z1)/2,t,va="center",ha="left",fontsize=12)
    if fr is not None: [a.plot([fr,x],[z,z],color="#aaa",lw=.6,zorder=0) for z in(z0,z1)]
def lab(a,t,xy,to,c="k"): a.annotate(t,xy,to,fontsize=11.5,ha="center",va="center",color=c,zorder=30,arrowprops=dict(arrowstyle="-",lw=.9,color=c),bbox=dict(fc="w",ec="#aaa",pad=3))
def zapisz(fig,p): fig.savefig(A/p,dpi=80,bbox_inches="tight",facecolor="w"); plt.close(fig); print("WYNIK",p)
H4,co=P["beam_h"]/2,Q["mid_t"]/2+Q["gap"]+Q["cheek_t"]; ci=co-Q["cheek_t"]; ce=co+Q["pin_head_t"]; rp=P["pin_d"]/2; T0=P["hole"]["throat_d"]/2; TC=T0+2.5*np.tan(np.arctan(r/P["rod_len"])+np.radians(P["hole"]["cone_extra_deg"]))      # TC: otwor trzpienia przy scianie dysku
RO=np.hypot(r,P["rod_len"])+P["rod_over"]; b0,b1=Q["bridge"]; m0,m1=Q["midbar"]; K0,K1=B["br_bot"][1]+1,B["br_top"][0]-1; ax0,axf,axt=F["axle_tip_y"],F["axle_flange_y"],F["axle_flange_t"]; XS=M["shaft_from_end"]
ZK=dict(P=(352.5,21,-1),L=(7.5,159,1))       # kat zeba kola posredniego i zebnika oraz kierunek magnesow, zgodnie ze zlozeniem (sprawdz())
LACZ=[tuple(p) for n in("deck_pins","tray_pins","spacer_pins") for p in F[n]]+[(s_*F["front_pin"][0],F["front_pin"][1]) for s_ in(-1,1)]
def kolo(a,x,y,z,off,fc,ec,zo=6):
    """kolo zebate o ewolwentowych zebach jak w modelu (bez wyciec), zab na kierunku off [st.]; kropki: srednica podzialowa"""
    q=np.radians(F["pa_deg"]); Rp=m*z/2; Rb=Rp*np.cos(q); Ra=Rp+m; Rf=Rp-1.25*m; inv=lambda v:np.tan(v)-v; h=(np.pi*m/2-F["tooth_thin"])/2/Rp+inv(q); rs=np.linspace(max(Rb,Rf),Ra,9); w=h-inv(np.arccos(np.minimum(1,Rb/rs)))
    if Rf<Rb: rs=np.r_[Rf,rs]; w=np.r_[w[0],w]
    v=[(p,np.radians(off)+2*np.pi*i/z+s_) for i in range(z) for p,s_ in[*zip(rs,-w),*zip(rs[::-1],w[::-1])]]; a.add_patch(Polygon([(x+p*np.cos(t),y+p*np.sin(t)) for p,t in v],fc=fc,ec=ec,lw=1.2,zorder=zo)); a.add_patch(Circle((x,y),Rp,fc="none",ec="#777",ls=":",lw=1,zorder=zo+.1))
def kr(a,x,y,d,**k): a.add_patch(Circle((x,y),d/2,**k))
def noga(a,phi,q=1,duch=False,z=5):
    """noga w plaszczyznie y-z ze sworzniami; q=-1: odbicie; zwraca dolny sworzen szpikulca"""
    *_,pit=foot(r,np.radians(phi)); u=np.array([np.cos(pit),np.sin(pit)]); n=np.array([-u[1],u[0]]); o=np.array([hy,hz]); k=dict(alpha=.22,ls="--") if duch else {}; e=o+u*L; S_=lambda c,pts:[(c+u*x+n*y)*[q,1] for x,y in pts]; luk=lambda c,R_,f0,f1_:[(c+R_*np.cos(f),R_*np.sin(f)) for f in np.linspace(f0,f1_,16)]; p2=np.pi/2; h=P["rod_d"]/2
    a.add_patch(Polygon((e+Z.outline())*[q,1],fc="#f0b7a5",ec="#8f3416",lw=1.4,zorder=z-.1,**k)); a.add_patch(Polygon(S_(o+[0,s],luk(L,H4,-p2,p2)+luk(0,H4,p2,3*p2)),fc="#cfe9cf",ec="#23662b",lw=1.4,zorder=z,**k))
    a.add_patch(Polygon(S_(o,luk(L,H4,-p2,p2)+[(-b1,H4),(-b1,h)]+luk(-RO+h,h,p2,3*p2)+[(-b1,-h),(-b1,-H4)]),fc="#3fa34d",ec="#143d19",lw=1.6,zorder=z,**k))
    if not duch:
        for c in(o,o+[0,s]):
            for x0,x1 in([(m0,m1)]+([(-b1,-b0)] if c is o else [])): a.add_patch(Polygon(S_(c,[(x0,-H4),(x1,-H4),(x1,H4),(x0,H4)]),fc="none",ec="#143d19",ls=":",lw=1.3,zorder=z+.1))
        for c in(o,o+[0,s],e,e+[0,s]): kr(a,q*c[0],c[1],Q["pin_head_d"],fc="#555",ec="k",zorder=z+.2); kr(a,q*c[0],c[1],P["pin_d"],fc="#aaa",ec="k",zorder=z+.3); os_(a,q*c[0],c[1],5.5)
    return e
def zwrotnica(a,q=1,z=1.5):
    R(a,q*(hy-6),q*(hy+6),K0,K1,fc="#bcd3ea",ec="#24527f",lw=1.4,zorder=z); h=P["yaw_pin_d"]/2; g=Q["yaw_pin_head_d"]/2; i=Q["yaw_pin_in"]; t=Q["yaw_pin_head_t"]
    for v0,v1,v2 in((K1-i,B["br_top"][1],B["br_top"][1]+t),(K0+i,B["br_bot"][0],B["br_bot"][0]-t)): R(a,q*(hy-h),q*(hy+h),v0,v1,fc="#999",ec="k",zorder=z+.3); R(a,q*(hy-g),q*(hy+g),v1,v2,fc="#555",ec="k",zorder=z+.3)
def przekroj_dysku(a,phi=90,q=1,z=1.2,hatch=None):
    """scianka, nieruchoma os z kryza, dysk z otworem trzpienia o ksztalcie klepsydry"""
    kw=lambda h:dict(hatch=h) if hatch else {}
    R(a,q*yi,q*yo,B["z_bot"],B["br_top"][1],fc="#ddd",ec="#555",zorder=z,**kw("//")); R(a,q*yo,q*F["boss_y"],hz-F["boss_d"]/2,hz+F["boss_d"]/2,fc="#ddd",ec="#555",zorder=z,**kw("//"))
    [R(a,q*yo,q*(hy+8),*B[n],fc="#ddd",ec="#555",zorder=z-.1) for n in("br_bot","br_top")]; Ra=Rk+m; R(a,q*g0,q*g1,hz-Ra,hz+Ra,fc=CD,ec="#8a6510",lw=1.4,zorder=z,**kw("\\\\")); zh=hz+r*np.sin(np.radians(phi)); a.add_patch(Polygon([(q*g0,zh-TC),(q*25,zh-T0),(q*g1,zh-TC),(q*g1,zh+TC),(q*25,zh+T0),(q*g0,zh+TC)],fc="w",ec="#8a6510",zorder=z+.1))
    R(a,q*ax0,q*axf,hz-F["axle_d"]/2,hz+F["axle_d"]/2,fc="#999",ec="k",zorder=z+.2); R(a,q*axf,q*(axf+axt),hz-F["axle_flange_d"]/2,hz+F["axle_flange_d"]/2,fc="#555",ec="k",zorder=z+.2)
# ---------------------------------------------------------------- 1. noga
def szkic_nogi():
    fig=plt.figure(figsize=(26,24)); g=fig.add_gridspec(3,2,width_ratios=[1.15,1],hspace=.17,wspace=.1); a=fig.add_subplot(g[:2,0]); T=fig.add_subplot(g[0,1]); D=fig.add_subplot(g[1,1]); gg=g[2,:].subgridspec(1,3); k=fig.add_subplot(gg[0]); w=fig.add_subplot(gg[1]); b=fig.add_subplot(gg[2]); gx=lambda v:v-ZG
    przekroj_dysku(a); zwrotnica(a); noga(a,270,duch=True,z=2.5); e=noga(a,90); up=foot(r,-np.pi/2)[2]-ZG; y1=foot(r,np.pi/2)[1]
    linia(a,[4,hy],[hz,hz]); linia(a,[hy,hy],[30,126]); linia(a,[0,0],[ZG-30,126]); a.plot([-5,142],[ZG,ZG],"k",lw=2)
    lab(a,"oś pionowa nogi, y = 45",(hy,124),(30,133),CO); lab(a,"oś dysku, z = 70",(5,hz),(-13,79),CO); lab(a,"oś robota",(0,0),(-13,8),CO); lab(a,"ścianka",(16,100),(-6,106)); lab(a,"dysk\n(z zębami Ø39)",(25,53),(0,48)); lab(a,"nieruchoma oś\nz kryzą",(28,69),(6,28)); lab(a,"trzpień w otworze dysku",(24,hz+8.4),(-1,124)); lab(a,"zwrotnica",(41,61),(29,31)); lab(a,"belka górna",(62,87),(82,133)); lab(a,"belka dolna z trzpieniem\n(jeden element)",(60,64),(58,24)); lab(a,"szpikulec",(92,20),(66,-6)); lab(a,"noga uniesiona\n(pół obrotu dalej)",(74,122),(112,131)); lab(a,"mostek",(33.5,74.5),(8,92)); lab(a,"4 sworznie Ø4\nz zatyczkami",(e[0],e[1]),(67,40)); lab(a,"sworzeń pionowy Ø6",(43,41),(22,-6))
    a.annotate("",(12,hz),(12,hz+r),arrowprops=dict(arrowstyle="<->",shrinkA=0,shrinkB=0),zorder=25); a.plot([9,25],[hz+r]*2,color="#999",lw=.7,zorder=24); a.text(11.3,hz+r+1,"r = "+f"{r}".replace(".",","),ha="right",va="bottom",fontsize=12)
    dimz(a,ZG,e[1],112,f1(gx(e[1])),e[0]); dimz(a,e[1],e[1]+s,112,f1(s),e[0]); dimz(a,e[1]+s,e[1]+s+Z.TOP,112,f1(Z.TOP),70); dimz(a,ZG,ZG+up,126,f"{up:.0f}\nuniesienie",90); dimz(a,ZG,hz,-18,f1(gx(hz)),4,1)
    dimx(a,0,25,ZG-9,"25",ZG); dimx(a,25,hy,ZG-9,"20",ZG); dimx(a,hy,y1,ZG-9,f1(y1-hy),ZG); dimx(a,0,y1,ZG-19,f"{f1(y1)}, od osi robota do stopy",ZG); dimx(a,hy,e[0],ZG-29,f"{f1(e[0]-hy)} (belka {f1(L)} między osiami)",ZG)
    a.set_xlim(-26,146); a.set_ylim(ZG-33,138); a.set_xlabel("y [mm]"); a.set_ylabel("z [mm]"); a.set_title("Widok od przodu: otwór dysku u góry = noga na ziemi (kropki: poprzeczki łączące policzki)",fontsize=14)
    # rzut i przekroj z gory, belka wyprostowana
    H=Q["mid_t"]/2; yd=25; O=np.vstack([Z.outline(),Z.outline()[:1]]); y2=hy+L; cr=[p[0]-p[1]*(v[0]-p[0])/(v[1]-p[1]) for p,v in zip(O[:-1],O[1:]) if p[1]*v[1]<0]
    def sw(ax,y): R(ax,y-rp,y+rp,-co,co,fc="#999",ec="k",zorder=9); R(ax,y-3.5,y+3.5,co,ce,fc="#999",ec="k",zorder=9); R(ax,y-3.5,y+3.5,-co,-ce,fc="#444",ec="k",zorder=9)
    for ax,ht in((T,None),(D,1)):
        R(ax,yi,yo,-24,24,fc="#ddd",ec="#555",hatch="//" if ht else None); R(ax,g0,g1,-Rk-m,Rk+m,fc=CD,ec="#8a6510",hatch="\\\\" if ht else None,zorder=2)
        linia(ax,[4,103],[0,0]); ax.set_aspect("equal"); ax.set_xlim(2,112); ax.set_ylim(-29,30); ax.set_ylabel("x wzdłuż robota [mm]")
    R(T,yo,hy+8,-8,8,fc="#eee",ec="#555",zorder=12); kr(T,hy,0,Q["yaw_pin_head_d"],fc="#555",ec="k",zorder=13); os_(T,hy,0,7); R(T,y2+O[:,0].min(),y2+O[:,0].max(),-H,H,fc="#f0b7a5",ec="#8f3416",lw=1.4,zorder=6)
    for q in(1,-1): R(T,hy-H4,y2+H4,q*ci,q*co,fc="#cfe9cf",ec="#23662b",lw=1.4,zorder=8)
    R(T,hy+m0,hy+m1,-ci,ci,fc="#cfe9cf",ec="#23662b",lw=1.4,zorder=8); sw(T,hy); sw(T,y2)
    lab(T,"wspornik ścianki\ni łeb sworznia",(40,3),(38,25)); lab(T,"belka górna: 2 policzki\ni poprzeczka",(hy+19,5),(72,24)); lab(T,"szpikulec",(98,2),(103,16)); lab(T,"zatyczka",(y2,-ce+.5),(94,-20)); lab(T,"dysk",(25,-15),(38,-22)); T.annotate("",(76,-ce),(76,ce),arrowprops=dict(arrowstyle="<->"),zorder=16); T.text(76,-15,f1(2*ce),ha="center",fontsize=12); T.set_title("Rzut nogi z góry",fontsize=14)
    D.add_patch(Polygon([(y2+H4,ci),(y2+H4,co),(hy-b1,co),(hy-b1,rp),(hy-RO,rp),(hy-RO,-rp),(hy-b1,-rp),(hy-b1,-co),(y2+H4,-co),(y2+H4,-ci),(hy+m1,-ci),(hy+m1,ci)],fc="#3fa34d",ec="#143d19",lw=1.6,zorder=7)); R(D,hy-b0,hy+m0,-ci,ci,fc="w",ec="#143d19",lw=1.6,zorder=7.1); R(D,hy-6,hy+6,-H,H,fc="#bcd3ea",ec="#24527f",hatch="//",lw=1.4,zorder=7.2); R(D,y2+min(cr),y2+max(cr),-H,H,fc="#f0b7a5",ec="#8f3416",hatch="//",lw=1.4,zorder=6); sw(D,hy); sw(D,y2); os_(D,hy,0,7)
    lab(D,"zwrotnica",(hy+4,-3),(50,-20)); lab(D,"belka dolna z trzpieniem: 2 policzki,\nmostek i poprzeczka, jeden element",(hy+19,-5.5),(80,-22)); lab(D,"mostek",(hy-11,6),(35,24)); lab(D,"szpikulec",(y2+5,3),(102,16)); lab(D,"trzpień Ø4\nw otworze dysku",(23,0),(31,-24)); lab(D,"oś pionowa nogi",(hy,0),(56,24),CO); dimx(D,hy,y2,14,f1(L),ce); D.set_xlabel("y, odległość od osi robota [mm]"); D.set_title("Przekrój przez belkę dolną (wyprostowaną), widok z góry",fontsize=14)
    # dysk
    kolo(k,0,0,G["z_disc"],90,CD,"#8a6510",2); kr(k,0,0,F["axle_flange_d"],fc="#999",ec="k",zorder=4); kr(k,0,r,2*TC,fc="#fff6df",ec="#8a6510",zorder=4); kr(k,0,r,2*T0,fc="w",ec="k",zorder=4.1); kr(k,0,r,P["rod_d"],fc="#3fa34d",ec="k",zorder=4.2); os_(k,0,0,5); os_(k,0,r,5); k.annotate("",(-7,0),(-7,r),arrowprops=dict(arrowstyle="<->",shrinkA=0,shrinkB=0),zorder=9); [k.plot([-8,0],[v,v],color="#777",lw=.7,zorder=5) for v in(0,r)]; k.text(-7.6,r/2,"r = "+f"{r}".replace(".",","),ha="right",va="center",fontsize=12,zorder=9)
    lab(k,"otwór na wprost zęba",(0,18.6),(0,24),"#1f5fbf"); lab(k,"nieruchoma oś Ø4,\nkryza Ø5,8",(2,-2),(12,-24)); lab(k,"średnica podziałowa 36",(-12.7,-12.7),(-14,-24)); k.set_xlim(-26,26); k.set_ylim(-27,27); k.set_title("Dysk z zewnątrz: 24 zęby, moduł 1,5 (bez wycięć)",fontsize=14)
    # wezel
    X=lambda x0,x1,z0,z1,**kw:R(w,x0,x1,z0,z1,**kw); X(-H,H,-9,9,fc="#f0b7a5",ec="#8f3416",hatch="//",lw=1.4); [X(q*ci,q*co,-H4,H4,fc="#3fa34d",ec="#143d19",hatch="\\\\",lw=1.4) for q in(1,-1)]; X(-co,co,-2,2,fc="#999",ec="k",zorder=5); X(co,ce,-3.5,3.5,fc="#999",ec="k",zorder=5); w.add_patch(Polygon([(-ce,-3.5),(-co,-3.5),(-co,-1),(-co+5,-1),(-co+5,1),(-co,1),(-co,3.5),(-ce,3.5)],fc="#444",ec="k",zorder=6)); linia(w,[-14,14],[0,0])
    lab(w,"szpikulec\n(obraca się swobodnie)",(0,7),(0,13)); lab(w,"policzek belki",(6.4,3),(11.5,9)); lab(w,"policzek belki",(-6.4,3),(-11.5,9)); lab(w,"sworzeń z łbem,\nciasno w policzkach",(4.5,-1.4),(9.5,-10)); lab(w,"zatyczka wciskana\nw sworzeń",(-8.7,-2.8),(-9.5,-10)); w.set_xlim(-18,18); w.set_ylim(-14,17); w.set_title("Węzeł sworznia poziomego w przekroju",fontsize=14)
    f=np.linspace(0,2*np.pi,300); x,_,z,*_=foot(r,f); b.plot(x,z,color="#c0f",lw=2.5); b.plot(r*np.cos(f),r*np.sin(f),"--",color="#3fa34d",lw=2); os_(b,0,0,2); dimx(b,x.min(),x.max(),-20,f"krok {np.ptp(x):.0f}",0); dimz(b,z.min(),z.max(),21,f"{np.ptp(z):.0f}",0,.7); b.text(0,z.max()+1,"tor stopy",ha="center",fontsize=12,color="#80a"); b.text(0,r+.8,"tor trzpienia",ha="center",fontsize=12,color="#23662b"); b.set_xlim(-26,28); b.set_ylim(-23,20); b.set_title("Tor stopy i trzpienia, widok z boku robota",fontsize=14); b.set_xlabel("x, kierunek jazdy [mm]")
    for q in(a,k,w,b): q.set_aspect("equal")
    fig.suptitle("ANT, szkic nogi (wszystkie 8 nóg jest takich samych)",fontsize=20,y=.915); zapisz(fig,"01_szkic_nogi/szkic_nogi_bok.png")
# ---------------------------------------------------------------- 2. platforma z boku
def bok(a,sd):
    q=1 if sd=="P" else -1; ki,kz,km=ZK[sd]; X0=q*(sx-XS); N=lambda d:X0+q*d
    R(a,-HL,HL,B["z_bot"],B["br_top"][1],fc="#f3f3f3",ec="#555",lw=1.6,zorder=0); E=lambda n,x0,l,z0,h,c:R(a,x0,x0+l,z0,z0+h,fc=c,ec="#444",lw=1.2,zorder=2)
    R(a,-HL,W["panel_x"],B["deck_z"],dz,fc="#bbb",ec="#666",zorder=1); R(a,-HL,HL,B["tray_z"],tz,fc="#bbb",ec="#666",zorder=1)
    e=F["cable_rib"]; [E(0,x-e["t"]/2,e["t"],dz,(e["rear_h"] if x==e["x"][0] else e["slot_h"])+e["top"],"#bbb") for x in e["x"]+e["half"]]; K_=F["truss"]; m_,(a_,b_)=K_["mid"],K_["side"]
    for z0,z1,L in((*K_["low"],[(-m_,m_),(a_,b_) if q<0 else (-b_,-a_)]),(*K_["high"],[(-m_,m_),(a_,b_),(-b_,-a_)])):
        for u,v in L:      # poprzeczki kratownicy (osie) i obrys pola
            w_=(z0 if z0>hz else z1); y_=(z1 if z0>hz else z0); i_,o_=sorted((u,v),key=abs); a.add_patch(Rectangle((u,z0),v-u,z1-z0,fc="none",ec="#888",ls="--",lw=1,zorder=.5)); [a.plot(p,(w_,y_),color="#888",lw=1,ls="--",zorder=.5) for p in([(0,u),(0,v)] if u<0<v else [(i_,o_)])]
    zp=dz+F["pico_post_h"]; E(0,K["x0"],K["len"],zp,4,"#1b8f5a"); E(0,K["x0"]-K["usb_out"],7,zp+1,2.6,"#aaa"); E(0,P["driver"]["x0"],P["driver"]["len"],dz+P["driver"]["post_h"],3.6,"#c86bd0"); E(0,P["buck"]["x0"],P["buck"]["len"],dz-1.6,1.6+P["buck"]["h"],"#f0a040")
    for h in F["holder_x"]: E(0,h-F["holder"][0]/2,F["holder"][0],tz,F["holder"][2],"#d5dde8"); E(0,h-P["cell"]["len"]/2,P["cell"]["len"],tz+10.5-P["cell"]["d"]/2,P["cell"]["d"],"#6aa6e8")
    e=P["fuse"]; E(0,e["x"]-e["cap_d"]/2,e["cap_d"],tz,e["cap_h"],"#333"); E(0,e["x"]-e["body_d"]/2,e["body_d"],tz-e["depth"],e["depth"]-B["tray_t"],"#555"); E(0,e["x"]-e["nut_d"]/2,e["nut_d"],B["tray_z"]-e["nut_t"],e["nut_t"],"#ddd")
    x1=HL+S["plate_t"]; x2=x1+S["standoff"]; R(a,HL,x1,tz,S["z0"]+S["h"],fc="#bbb",ec="#444",zorder=3); [R(a,x1,x2,S["z0"]+10+i*7.5-2,S["z0"]+10+i*7.5+2,fc="#bbb",ec="#444",zorder=3) for i in(-1,1)]; R(a,x2,x2+S["pcb_t"],S["z0"],S["z0"]+S["h"],fc="#1f6fb5",ec="#0c3357",zorder=3); R(a,x2+S["pcb_t"],x2+S["depth"]-0,S["z0"]+2,S["z0"]+18,fc="#d9d9d9",ec="#444",zorder=3)
    xp=W["panel_x"]; R(a,xp-W["panel_t"],xp,W["panel_z0"],dz,fc="#bbb",ec="#444",zorder=2); R(a,xp-W["thread_len"]-W["body_len"],xp,W["z"]-5.7,W["z"]+5.7,fc="#e8a0a0",ec="#722",zorder=1.5); R(a,xp,xp+W["bezel_t"],W["z"]-W["bezel"]/2,W["z"]+W["bezel"]/2,fc="#d03030",ec="#722",zorder=2); R(a,xp+W["bezel_t"],xp+10,W["z"]-5.5,W["z"]+5.5,fc="#e87070",ec="#722",zorder=2)
    for x,z in LACZ: kr(a,x,z,Q["yaw_pin_head_d"],fc="#bbb",ec="#555",zorder=4)
    R(a,N(0),N(M["gearbox_len"]),sz-M["w"]/2,sz+M["w"]/2,fc="#ffe14d",ec="#8a7400",lw=1.4,zorder=3); R(a,N(M["gearbox_len"]),N(M["len"]),sz-9.75,sz+9.75,fc="#d5d5d5",ec="#777",lw=1.3,zorder=3); kr(a,N(M["peg_from_end"]),sz,M["peg_d"],fc="#c9a800",ec="k",zorder=3.5)
    for i in(-1,1): kr(a,N(M["mount_from_end"]),sz+i*M["mount_spacing"]/2,M["screw_head_d"],fc="#999",ec="k",zorder=4.5); a.plot(N(M["mount_from_end"]),sz+i*M["mount_spacing"]/2,"k+",ms=8,zorder=4.6)
    for x in hips: [R(a,x-B["br_w"]/2,x+B["br_w"]/2,*B[n],fc="#ccc",ec="#444",lw=1.3,zorder=5) for n in("br_bot","br_top")]
    kolo(a,q*sx,sz,G["z_pinion"],kz,CZ,"#a01717",6.5); kr(a,q*sx,sz,G["pinion_screw_head"][0],fc="#999",ec="k",zorder=6.8); os_(a,q*sx,sz,5)
    for x in idl: kolo(a,x,hz,G["z_idler"],ki,CI,"#3c6b2a"); kr(a,x,hz,F["axle_flange_d"],fc="#999",ec="k",zorder=6.8); os_(a,x,hz,5)
    for t in F["magnet_deg"]: t=np.radians(ki+km*t); kr(a,G["sensor_r"]*np.cos(t),hz+G["sensor_r"]*np.sin(t),4,fc="none",ec="#d00",ls="--",lw=1.4,zorder=6.9)
    t=np.radians(ki+km*F["mark"]["deg"]); zn=np.array([np.cos(t),np.sin(t)]); kr(a,*(np.array([0,hz])+zn*F["mark"]["r"]),2.6,fc="#8000c0",ec="k",zorder=22); a.annotate("",np.array([0,hz])+zn*18.5,np.array([0,hz])+zn*3.5,arrowprops=dict(arrowstyle="-|>",lw=2.2,color="#8000c0",shrinkA=0,shrinkB=0),zorder=21); g=zn[1]>0; a.text(0,137,"znak u GÓRY" if g else "znak na DOLE",ha="center",va="center",fontsize=15,weight="bold",color="#8000c0",bbox=dict(fc="w",ec="#8000c0",pad=5),zorder=31)
    a.add_patch(Rectangle((-q*G["sensor_r"]-2.05,hz-1.6),4.1,3.18,fc="#d00",ec="k",zorder=7))
    for i,x in enumerate(hips):
        gk=kat(i,sd); t=np.radians(gk); g=gk==90; kolo(a,x,hz,G["z_disc"],gk,CD,"#8a6510"); h=(x+r*np.cos(t),hz+r*np.sin(t)); kr(a,x,hz,F["axle_flange_d"],fc="#999",ec="k",zorder=6.8); kr(a,*h,2*TC,fc="#fff6df",ec="#8a6510",zorder=6.8); kr(a,*h,P["rod_d"],fc="#1f5fbf",ec="k",zorder=22); os_(a,x,hz,5)
        a.annotate("",(x,hz+(18.5 if g else -18.5)),(x,hz),arrowprops=dict(arrowstyle="-|>",lw=2.2,color="#1f5fbf",shrinkA=0,shrinkB=0),zorder=21); a.plot([x,x],[B["br_bot"][0]-4,B["br_top"][1]+4],"-.",color=CO,lw=1,zorder=5.5)
        zf=foot(r,t)[2]; zt=zf+hz+s+Z.TOP; a.add_patch(Polygon([(x-2,zf),(x+2,zf),(x+4.5,zf+20),(x+4.5,zt-20),(x+2,zt),(x-2,zt),(x-4.5,zt-20),(x-4.5,zf+20)],fc="#e9896b",ec="#8f3416",ls="--",alpha=.2,zorder=8))
        a.text(x,ZG+2.5 if g else ZG+5,"na ziemi" if g else "uniesiona",ha="center",va="bottom",fontsize=11.5,color="#8f3416",bbox=dict(fc="w",ec="none",pad=1),zorder=10); a.text(x,137,"0°\notwór u GÓRY" if g else "180°\notwór na DOLE",ha="center",va="center",fontsize=15,weight="bold",color="#1f5fbf",bbox=dict(fc="w",ec="#1f5fbf",pad=5),zorder=31)
    a.plot([-150,150],[ZG,ZG],"k",lw=2); a.set_aspect("equal"); a.set_ylabel("z [mm]"); a.annotate("",(164,143),(138,143),arrowprops=dict(arrowstyle="-|>",lw=2.5)); a.text(151,138.5,"przód",ha="center",fontsize=13)
def szkic_bok():
    fig=plt.figure(figsize=(29,29)); gs=fig.add_gridspec(2,1,height_ratios=[1.2,1],hspace=.05); a,b=[fig.add_subplot(g) for g in gs]; bok(a,"P"); bok(b,"L")
    lab(a,"Pico W, USB z tyłu",(-100,83.5),(-153,98)); lab(a,"ogniwo 18650\nw koszyku",(-60,105),(-150,112)); lab(a,"przetwornica 5 V",(-12,79),(-72,125)); lab(a,"sterownik silników",(16,83),(0,121)); lab(a,"czujnik odległości\nHC-SR04",(134,105),(163,122)); lab(a,"bezpiecznik",(P["fuse"]["x"],tz+11),(78,124)); lab(a,"wyłącznik",(134,W["z"]),(163,W["z"]+12)); lab(a,"silnik prawy",(107,42),(158,40)); lab(a,"dysk = koło zębate\n24 zęby",(-124,62),(-155,62)); lab(a,"koło pośrednie\n24 zęby",(-72,55),(-72,20)); lab(a,"zębnik 12 zębów\n(silnik : dysk = 2 : 1)",(53,43),(8,14)); lab(a,"osie pionowe nóg",(-108,116),(-155,124),CO); lab(a,"czujnik Halla (czerwony),\nmagnesy na kole (kółka)",(-10,hz-1),(-20,29)); lab(a,"2 śruby M3 i sworzeń\nustalający silnika",(sx-XS+M["mount_from_end"],sz-9),(70,16)); lab(a,"nieruchoma oś\nz kryzą",(-108,69),(-155,40)); lab(a,"łącznik kadłuba",(-44,86),(-36,20)); lab(a,"wspornik",(-114,45),(-150,22))
    y=ZG-9; v=sorted((*hips,*idl)); [dimx(a,u,w,y,"36",hz) for u,w in zip(v,v[1:])]; [a.text(x,y-3,f"x = {f1s(x)}",ha="center",va="top",fontsize=12.5,color=CO) for x in v]; [b.text(x,ZG-3,f"x = {f1s(x)}",ha="center",va="top",fontsize=12.5,color=CO) for x in v]
    dimx(a,0,sx,y-13,f"oś silnika i zębnika x = {f1(sx)}"); a.plot([sx,sx],[y-13,sz],color="#aaa",lw=.6,zorder=0); dimx(a,-HL,HL,y-23,f"kadłub {2*HL}")
    [dimz(a,ZG,z,x,t,fr) for z,x,t,fr in((B["z_bot"],178,f1(B["z_bot"]-ZG),HL),(sz,190,f1(sz-ZG),sx),(hz,202,f1(hz-ZG),108),(B["br_top"][1],214,f1(B["br_top"][1]-ZG),HL),(foot(r,-np.pi/2)[2]+hz+s+Z.TOP,226,f1(foot(r,-np.pi/2)[2]+hz+s+Z.TOP-ZG),112))]; a.text(204,ZG-6,"wysokości nad podłogą:\nkadłub, oś silnika, osie kół,\ngóra ścianki, całość",ha="center",va="top",fontsize=12)
    a.set_xlim(-180,240); a.set_ylim(ZG-37,147); b.set_xlim(180,-240); b.set_ylim(ZG-10,147); b.set_xlabel("x [mm]"); a.set_title("PRAWA strona, patrząc z prawej",fontsize=17); b.set_title("LEWA strona, patrząc z lewej, w tej samej chwili",fontsize=17); lab(b,"silnik lewy",(-107,42),(-155,34)); lab(b,"zębnik",(-53,43),(-10,14)); lab(b,"czujnik Halla",(10,hz-1),(10,29))
    fig.text(.5,.066,"USTAWIANIE: patrząc z zewnątrz, po obu stronach robota otwory od lewej: góra, dół, góra, dół. Sąsiednie dyski różnią się o 180° (12 zębów); 1 ząb to 15°.\nŚRODKOWE koło pośrednie: znak (fioletowy) w tę samą stronę co otwór w PRZEDNIM dysku: oba u góry albo oba na dole. Kalibracja nie jest wtedy potrzebna.\nPozostałe koła pośrednie mogą wejść dowolnym zębem. Strony względem siebie wyrównuje program.",ha="center",va="center",fontsize=16,bbox=dict(fc="#eef4ff",ec="#1f5fbf",pad=10)); fig.suptitle("ANT, szkic platformy z boku: osie, zazębienie i ustawienie kół przy montażu (koła bez wycięć)",fontsize=22,y=.905); zapisz(fig,"02_szkic_platformy_bok/szkic_platformy_bok.png")
# ---------------------------------------------------------------- 3. platforma z gory, z przodu, przekroje
def szkic_gora():
    fig,(a,b)=plt.subplots(2,1,figsize=(25,28),gridspec_kw=dict(height_ratios=[2.1,1],hspace=.12)); e=HL+S["plate_t"]+S["standoff"]
    for sd,q in(("L",1),("P",-1)):
        for ax in(a,b): R(ax,-HL,HL,q*yi,q*yo,fc="#ddd",ec="#555",zorder=3); [R(ax,x-8,x+8,q*yo,q*(hy+8),fc="#eee",ec="#888",ls="--",zorder=1) for x in hips]
        n=lambda d:-q*(sx-XS+d); R(a,n(0),n(M["gearbox_len"]),q*yi,q*(yi-M["t"]),fc="#ffe14d",ec="#8a7400",zorder=2); R(a,n(M["gearbox_len"]),n(M["len"]),q*(yi-1),q*(yi-M["t"]+1),fc="#d5d5d5",ec="#777",zorder=2); xm=n(M["mount_from_end"]); R(a,xm-1.5,xm+1.5,q*(yi-M["t"]-4),q*yo,fc="#999",ec="k",zorder=3.5); R(a,xm-2.75,xm+2.75,q*yo,q*(yo+3),fc="#999",ec="k",zorder=3.5); xg=n(M["peg_from_end"]); R(a,xg-2,xg+2,q*yi,q*(yi+M["peg_h"]),fc="#c9a800",ec="k",zorder=3.5)
        X=-q*sx; R(a,X-6,X+6,q*yi,q*yo,fc="w",ec="none",zorder=3.6); R(a,X-G["sleeve_d"]/2,X+G["sleeve_d"]/2,q*G["sleeve_y"],q*g0,fc=CZ,ec="#a01717",zorder=3.8); R(a,X-Rz-m,X+Rz+m,q*g0,q*g1,fc=CZ,ec="#a01717",zorder=7); R(a,X-2.7,X+2.7,q*yi,q*(yi+M["shaft_out"]),fc="w",ec="k",zorder=7.5); linia(a,[X]*2,[q*4,q*33])
        R(a,q*10-3.4,q*10+3.4,q*yo,q*22.0,fc="#ddd",ec="#555",zorder=3); R(a,q*10-2,q*10+2,q*20.0,q*21.6,fc="#d00",ec="k",zorder=3.1)
        for x in(*hips,*idl): d=x in hips; R(a,x-Rk-m,x+Rk+m,q*g0,q*g1,fc=CD if d else CI,ec="#8a6510" if d else "#3c6b2a",alpha=.75,zorder=5 if d else 4); R(a,x-5,x+5,q*yo,q*F["boss_y"],fc="#ddd",ec="#555",zorder=3); R(a,x-2,x+2,q*ax0,q*axf,fc="#999",ec="k",zorder=6); R(a,x-2.9,x+2.9,q*axf,q*(axf+axt),fc="#555",ec="k",zorder=6); linia(a,[x]*2,[q*12,q*32])
        for i,x in enumerate(hips):
            yaw=foot(r,np.radians(kat(i,sd)-90))[3]; c=np.array([x,q*hy]); u=np.array([np.sin(yaw),q*np.cos(yaw)]); v=np.array([-u[1],u[0]]); BX=lambda x0,x1,w0,w1,fc,ec,z:a.add_patch(Polygon([c+u*x0+v*w0,c+u*x1+v*w0,c+u*x1+v*w1,c+u*x0+v*w1],fc=fc,ec=ec,lw=1.2,zorder=z))
            BX(-RO,-b1,-2,2,"#3fa34d","#143d19",8); [BX(-b1,L+H4,w*ci,w*co,"#3fa34d","#143d19",8) for w in(1,-1)]; BX(-b1,-b0,-ci,ci,"#3fa34d","#143d19",8); BX(m0,m1,-ci,ci,"#3fa34d","#143d19",8); BX(-6,6,-4.5,4.5,"#bcd3ea","#24527f",8); O=Z.outline()[:,0]; BX(L+O.min(),L+O.max(),-4.5,4.5,"#f0b7a5","#8f3416",7.8)
            for y in(0,L): BX(y-2,y+2,-co,co,"#999","k",8.2); BX(y-3.5,y+3.5,co,ce,"#999","k",8.2); BX(y-3.5,y+3.5,-co,-ce,"#444","k",8.2)
            for ax in(a,b): kr(ax,*c,6,fc="w",ec=CO,lw=2,zorder=21); os_(ax,*c,5)
            t=foot(r,np.linspace(0,6.3,99)); a.plot(x+t[0],q*t[1],color="#c0f",lw=2.5,zorder=22)
    for ax in(a,b): R(ax,HL,HL+3,-S["w_max"]/2,S["w_max"]/2,fc="#bbb",ec="#444",zorder=2); R(ax,e,e+1.2,-22.5,22.5,fc="#1f6fb5",ec="#0c3357",zorder=2); [R(ax,e+1.2,e+S["depth"],i*13.5-8,i*13.5+8,fc="#d9d9d9",ec="#444",zorder=2) for i in(-1,1)]; linia(ax,[-140,150],[0,0]); ax.set_aspect("equal"); ax.set_ylabel("y [mm]"); ax.set_xlim(-185,185)
    for x in(*hips,*idl): a.text(x,-122,f"x = {f1s(x)}",ha="center",fontsize=12.5,color=CO)
    [dimx(a,u,v,-114,"72",-45) for u,v in zip(hips,hips[1:])]; dimx(a,-HL,HL,-134,f"kadłub {2*HL}",-122); yf=foot(r,np.pi/2)[1]; dimz(a,0,hy,-150,f1(hy),-108); dimz(a,-yf,yf,-176,f"stopy\n{2*yf:.0f}",-125); dimz(a,0,25,152,"25",108); dimz(a,-yo,yo,164,f"{2*yo}",HL)
    lab(a,"silnik lewy,\noś x = "+f1s(-sx),(-sx,7),(-72,72)); lab(a,"silnik prawy,\noś x = "+f1(sx),(sx,-7),(72,-72)); lab(a,"dysk",(-40,25),(2,86)); lab(a,"koło pośrednie",(-4,25),(0,52)); lab(a,"czujnik Halla",(-10,-21),(0,-50)); lab(a,"zębnik z tuleją",(sx+6,-25),(72,-52)); lab(a,"śruby M3",(xm:=sx-XS+M["mount_from_end"],-16),(0,-68)); lab(a,"oś pionowa nogi",(108,45),(152,62),CO); lab(a,"osie kół",(72,31),(72,60),CO); lab(a,"tor stopy",(-125,88),(-150,108),"#80a"); lab(a,"czujnik\nodległości",(134,-18),(160,-42)); a.text(-168,62,"LEWA",fontsize=15,weight="bold"); a.text(-168,-66,"PRAWA",fontsize=15,weight="bold")
    a.annotate("",(180,108),(150,108),arrowprops=dict(arrowstyle="-|>",lw=2.5)); a.text(165,111,"przód",ha="center",fontsize=13); a.set_ylim(-140,118); a.set_title("Napęd i nogi w skrajnych wychyleniach (nogi: przekrój przez belki dolne)",fontsize=16)
    E=lambda p,w,c:R(b,p["x0"],p["x0"]+p["len"],-w/2,w/2,fc=c,ec="k",zorder=6); E(K,K["w"],"#5fbf92"); R(b,K["x0"]-1.3,K["x0"]+6,-4,4,fc="#aaa",ec="k",zorder=6.1); R(b,K["x0"]+41,K["x0"]+51,-10.5,10.5,fc="#ffd400",ec="k",zorder=6.1); E(P["driver"],P["driver"]["w"],"#dda6e2"); E(P["buck"],P["buck"]["w"],"#f3c07f"); [kr(b,K["x0"]+x,i*5.7,2.1,fc="w",ec="k",zorder=6.2) for x in(2,49) for i in(-1,1)]; [kr(b,P["driver"]["x0"]+12.7+i*10.16,6.35,2.2,fc="w",ec="k",zorder=6.2) for i in(-1,1)]; xp=W["panel_x"]; R(b,xp-23.5,xp,-5.7,5.7,fc="#e8a0a0",ec="#722",zorder=1.9); R(b,xp,xp+6.5,-7.75,7.75,fc="#d03030",ec="#722",zorder=1.9)
    for h in F["holder_x"]: R(b,h-38.5,h+38.5,-10.5,10.5,fc="none",ec="#1c4d85",ls="--",lw=2,zorder=8); R(b,h-32.75,h+32.75,-9.25,9.25,fc="none",ec="#1c4d85",ls=":",lw=1.5,zorder=8)
    kr(b,P["fuse"]["x"],0,P["fuse"]["cap_d"],fc="#444",ec="k",zorder=8); lab(b,"bezpiecznik",(P["fuse"]["x"],-4),(78,-38))
    lab(b,"Pico W (żółte: antena)",(-90,8),(-140,34)); lab(b,"USB",(-115,0),(-150,-20)); lab(b,"przetwornica 5 V",(-12,3),(-2,36)); lab(b,"sterownik silników",(16,-4),(4,-38)); lab(b,"2 × 18650 w koszykach,\npiętro wyżej",(60,10),(72,38)); lab(b,"wyłącznik\n(pod czujnikiem)",(129,-6),(156,-40)); lab(b,"oś pionowa nogi",(-36,-45),(-72,-38),CO); b.set_ylim(-60,60); b.set_xlabel("x [mm]"); b.set_title("Elektronika na pokładzie; ogniwa na tacy nad nią (przerywana linia)",fontsize=16); fig.suptitle("ANT, szkic platformy z góry",fontsize=20,y=.91); zapisz(fig,"03_szkic_platformy_gora/szkic_platformy_gora.png")
def szkic_przod():
    fig,a=plt.subplots(figsize=(22,16)); R(a,-yi,yi,B["deck_z"],dz,fc="#bbb",ec="#666",zorder=2); R(a,-yi,yi,B["tray_z"],tz,fc="#bbb",ec="#666",zorder=2)
    for sd,q in(("L",1),("P",-1)): przekroj_dysku(a,kat(3,sd),q); zwrotnica(a,q); noga(a,kat(3,sd),q); linia(a,[q*hy]*2,[30,124]); linia(a,[q*6,q*hy],[hz]*2)
    R(a,-yi,-yi+M["t"],sz-M["w"]/2,sz+M["w"]/2,fc="#ffe14d",ec="#8a7400",zorder=.6); R(a,-yi+1,-yi+M["t"]-1,sz-9.75,sz+9.75,fc="#d5d5d5",ec="#777",zorder=.7); R(a,-g0,-g1,sz-Rz-m,sz+Rz+m,fc=CZ,ec="#a01717",zorder=.9); linia(a,[-33,4],[sz]*2)
    zc=S["z0"]+10; R(a,-23.5,23.5,tz,S["z0"]+20.5,fc="#bbb",ec="#444",zorder=9); R(a,-22.5,22.5,S["z0"],S["z0"]+20,fc="#1f6fb5",ec="#0c3357",zorder=9.1)
    for i in(-1,1): kr(a,i*13.5,zc,16,fc="#d9d9d9",ec="k",zorder=9.2); kr(a,i*13.5,zc,12,fc="#333",ec="k",zorder=9.3); [kr(a,i*20,zc+j*7.5,2,fc="w",ec="k",zorder=9.4) for j in(-1,1)]
    R(a,-14,14,W["panel_z0"],B["deck_z"],fc="#ccc",ec="#555",zorder=6); kr(a,0,W["z"],W["bezel"],fc="#d03030",ec="#722",zorder=7); kr(a,0,W["z"],11,fc="#e87070",ec="#722",zorder=7.1); a.plot([-125,125],[ZG,ZG],"k",lw=2)
    [dimz(a,ZG,v,x,f1(v-ZG),fr) for v,x,fr in((B["z_bot"],112,yo),(sz,122,-4),(hz,132,hy),(zc,142,20))]; yf=foot(r,np.pi/2)[1]; dimx(a,-hy,0,ZG-9,f1(hy),ZG); dimx(a,0,yf,ZG-9,f1(yf),ZG); dimx(a,-hy,hy,ZG-19,f"osie pionowe {2*hy}",ZG)
    lab(a,"oś pionowa nogi",(-hy,123),(-76,132),CO); lab(a,"oś dysku",(-34,hz),(-62,26),CO); lab(a,"oś silnika i zębnika",(-31,sz),(-52,8),CO); lab(a,"zębnik",(-25,39),(-30,-2)); lab(a,"silnik prawy",(-4,40),(0,14)); lab(a,"czujnik odległości HC-SR04",(0,113),(0,132)); lab(a,"wyłącznik",(5,W["z"]-4),(28,-6)); lab(a,"dysk",(25,56),(34,22)); lab(a,"noga na ziemi",(97,20),(72,0)); lab(a,"noga uniesiona",(-95,40),(-106,6))
    a.set_xlim(-128,158); a.set_ylim(ZG-24,138); a.set_aspect("equal"); a.set_xlabel("y [mm] (lewa strona rysunku = PRAWA strona robota); wysokości po prawej liczone od podłogi"); a.set_ylabel("z [mm]"); a.set_title("ANT, szkic z przodu (przednia para nóg, dyski w przekroju)",fontsize=19); zapisz(fig,"03_szkic_platformy_gora/widok_przod.png")
def szkic_przekroje():
    fig,(a,b,c)=plt.subplots(1,3,figsize=(29,14),gridspec_kw=dict(width_ratios=[1,1.15,1.1],wspace=.13)); dl=Rk+Rz; d0=-(sz-B["z_bot"])/np.cos(MA); Wd=dict(fc="#ddd",ec="#555",hatch="//")
    # a: plaszczyzna przez os silnika i os kola posredniego
    R(a,yi,yo,d0,-6,**Wd); R(a,yi,yo,6,54,**Wd); R(a,yo,F["boss_y"],dl-5,dl+5,**Wd); R(a,yi-M["t"],yi,-M["w"]/2,M["w"]/2,fc="#ffe14d",ec="#8a7400",lw=1.4); tip=yi+M["shaft_out"]; Rm=G["sleeve_d"]/2
    a.add_patch(Polygon([(15,-Rm),(g0,-Rm),(g0,-Rz-m),(g1,-Rz-m),(g1,Rz),(g0,Rz),(g0,Rm),(15,Rm)],fc=CZ,ec="#a01717",hatch="\\\\",lw=1.4,zorder=3)); R(a,yi,tip,-2.7,2.7,fc="w",ec="k",zorder=4); R(a,tip-6,g1-1.8,-1.25,1.25,fc="#777",ec="k",zorder=5); R(a,g1-1.8,g1,-2.5,2.5,fc="#777",ec="k",zorder=5)
    R(a,g0,g1,dl-Rk,dl+Rk+m,fc=CI,ec="#3c6b2a",hatch="\\\\",lw=1.4,zorder=3); R(a,ax0,axf,dl-2,dl+2,fc="#999",ec="k",zorder=5); R(a,axf,axf+axt,dl-2.9,dl+2.9,fc="#555",ec="k",zorder=5); linia(a,[-8,36],[0,0]); linia(a,[6,36],[dl,dl]); dimz(a,0,dl,38,f"{f1(dl)}\n(9 + 18)",28)
    lab(a,"silnik oparty\no ściankę",(2,-6),(0,-20)); lab(a,"zębnik z tuleją na osi silnika\n(oś do zmierzenia)",(20,-4.5),(24,-22)); lab(a,"śrubka w czole osi",(g1-.8,1.5),(38,-9)); lab(a,"ścianka",(16,40),(4,44)); lab(a,"koło pośrednie",(25,40),(38,46)); lab(a,"NIERUCHOMA oś Ø4 z kryzą,\nwciskana w ślepy otwór",(18,dl),(2,16)); a.set_ylim(-26,56); a.set_xlim(-9,48); a.set_ylabel("odległość od osi silnika [mm]"); a.set_title("Przez oś silnika i oś koła pośredniego\n(płaszczyzna odchylona o 33° od pionu)",fontsize=15)
    # b: dysk i trzpien
    przekroj_dysku(b,hatch=1); t=np.arctan2(-r,P["rod_len"]); u=np.array([np.cos(t),np.sin(t)]); v=np.array([-u[1],u[0]]); o=np.array([hy,hz]); PL=lambda x0,x1,w:[o+u*x0-v*w,o+u*x1-v*w,o+u*x1+v*w,o+u*x0+v*w]; b.add_patch(Polygon(PL(-RO,-b1,2),fc="#3fa34d",ec="#143d19",lw=1.6,zorder=5)); b.add_patch(Polygon(PL(-b1,12,4),fc="#3fa34d",ec="#143d19",lw=1.6,zorder=5)); os_(b,hy,hz,5); linia(b,[8,52],[hz]*2); linia(b,[hy]*2,[44,100]); b.plot([14,46],[hz+r]*2,color="#1f5fbf",lw=1,ls="--",zorder=6); dimz(b,hz,hz+r,49,"r = "+f"{r}".replace(".",","),46); dimx(b,25,hy,50,"20",hz)
    lab(b,"trzpień w otworze o kształcie klepsydry\n(najwęziej w środku dysku)",(25,hz+r),(34,98)); lab(b,"oś dysku, nieruchoma",(10,hz),(10,60),CO); lab(b,"oś pionowa nogi",(hy,88),(53,92),CO); lab(b,"belka dolna",(50,67.5),(54,60)); lab(b,"dysk",(25,54),(34,56)); lab(b,"kryza",(28,68),(36,63)); lab(b,"nadlew ścianki",(20,66),(8,52)); b.set_xlim(2,60); b.set_ylim(46,102); b.set_ylabel("z [mm]"); b.set_title("Przez oś dysku i trzpień (noga na ziemi)",fontsize=15)
    # c: czujnik Halla, z gory na wysokosci osi
    HA=P["hall"]; y1=HA["front_y"]-HA["skin"]; c.add_patch(Polygon([(-24,yi),(24,yi),(24,yo),(13.4,yo),(13.4,HA["front_y"]),(6.6,HA["front_y"]),(6.6,yo),(5,yo),(5,F["boss_y"]),(-5,F["boss_y"]),(-5,yo),(-24,yo)],**Wd)); R(c,7.8,12.2,yi,y1,fc="w",ec="#555"); R(c,7.95,12.05,y1-HA["t"],y1,fc="#d00",ec="k",zorder=4); R(c,-Rk-m,Rk+m,g0,g1,fc=CI,ec="#3c6b2a",hatch="\\\\",lw=1.4); [R(c,i*10-2,i*10+2,g0,g0+2,fc="#666",ec="k",zorder=4) for i in(-1,1)]; R(c,-2,2,ax0,axf,fc="#999",ec="k",zorder=4); R(c,-2.9,2.9,axf,axf+axt,fc="#555",ec="k",zorder=4); linia(c,[0,0],[10,32]); linia(c,[10,10],[11,30]); dimx(c,0,10,30.6,"10",28)
    lab(c,"czujnik Halla wklejany\nod środka, opisem do koła",(10,y1-.8),(14,8)); lab(c,"magnes Ø4 × 2",(-10,g0+1),(-14,34)); lab(c,"koło pośrednie środkowe",(16,25),(14,36)); lab(c,"ścianka",(-16,16),(-16,8)); c.text(0,3.2,f"od czoła czujnika do magnesu ok. {f1(g0-y1)} mm",ha="center",fontsize=13); c.set_xlim(-24.5,24.5); c.set_ylim(1,40); c.set_ylabel("odległość od osi robota [mm]"); c.set_xlabel("x [mm]"); c.set_title("Czujnik Halla z góry, magnes naprzeciw czujnika\n(strona lewa)",fontsize=15)
    for q in(a,b): q.set_xlabel("odległość od osi robota [mm]")
    for q in(a,b,c): q.set_aspect("equal")
    fig.suptitle("ANT, przekroje napędu",fontsize=20,y=.97); zapisz(fig,"03_szkic_platformy_gora/przekroje.png")
def sprawdz(plik):
    """porownanie osi kol i katow otworow ze zlozeniem 3D (klatka 90 st.)"""
    D=np.load(plik); zle=0; n=0
    for k,T in zip(map(str,D["n"]),D["M"][6]):
        if not k.startswith(("dysk","kolo","zebnik")): continue
        sd=k[-1]; x,z=T[0,3],T[2,3]; n+=1
        if k.startswith("zebnik"): ok=abs(x-(sx if sd=="P" else -sx))<.01 and abs(z-sz)<.01
        elif k.startswith("kolo"): ok=min(abs(x-q) for q in idl)<.01 and abs(z-hz)<.01
        else: i=int(np.argmin([abs(x-q) for q in hips])); v=T[:3,0]; ok=abs(x-hips[i])<.01 and abs(z-hz)<.01 and abs((np.degrees(np.arctan2(v[2],v[0]))-kat(i,sd)+180)%360-180)<.01
        w=ZK[sd][1 if k.startswith("zebnik") else 0] if not k.startswith("dysk") else None; ok=ok and (w is None or abs((np.degrees(np.arctan2(T[2,0],T[0,0]))-w+180)%360-180)<.01); zle+=not ok
    print("ZLE" if zle or n!=16 else "OK ",f"WYNIK osie i katy kol zgodne z modelem 3D: {n-zle} z {n} kol")
if __name__=="__main__":
    if len(sys.argv)>1: sprawdz(sys.argv[1])
    szkic_nogi(); szkic_bok(); szkic_gora(); szkic_przod(); szkic_przekroje()
