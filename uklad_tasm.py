"""Szkic od gory: jak ulozyc tasmy i przewody na pokladzie (uklad_tasm.png). Polozenia z params.json, dlugosci z dlugosci_kabli.py. Os y rozciagnieta 2,5 raza."""
import json, pathlib, sys; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle
from dlugosci_kabli import DL, nozka
P=json.loads((H/"params.json").read_text(encoding="utf-8")); F,B,W,K,D,E,S=[P[k] for k in("platform","body","switch","pico","driver","buck","sonar")]
SK=2.5; yi,yo,HL=B["wall_y"],B["wall_y"]+B["wall_t"],B["half_len"]; CE="#d00000"; MA="#222222"; SY="#1f6fd0"; SY2="#7a30b0"; MO="#e08a00"
fig,ax=plt.subplots(3,1,figsize=(27,38),gridspec_kw=dict(height_ratios=[1,1,.33],hspace=.07))
def R(a,x0,x1,y0,y1,fc,ec="#555",**k): a.add_patch(Rectangle((x0,y0*SK),x1-x0,(y1-y0)*SK,fc=fc,ec=ec,**{"lw":1.3,"zorder":1,**k}))
def T(a,x,y,t,s=15,c="k",**k): a.text(x,y*SK,t,fontsize=s,color=c,**{"ha":"center","va":"center","zorder":30,**k})
def L(a,p,c,lw=3.4,dol=False,z=10): a.plot([q[0] for q in p],[q[1]*SK for q in p],color=c,lw=lw,ls=(0,(2.2,1.3)) if dol else "-",zorder=4 if dol else z,solid_joinstyle="round",solid_capstyle="round")
def kon(a,x,y,c): a.plot([x],[y*SK],"o",ms=7,color=c,mec="k",mew=.8,zorder=20)
def etyk(a,t,xy,poz,c): a.annotate(t,(xy[0],xy[1]*SK),(poz[0],poz[1]*SK),fontsize=17,ha="center",va="center",zorder=40,arrowprops=dict(arrowstyle="-|>",lw=1.8,color=c,shrinkB=2),bbox=dict(fc="w",ec=c,lw=2.2,pad=5))
def tlo(a,tyt):
    R(a,-HL,W["panel_x"],-yi,yi,"#e4eaf1"); [R(a,-HL,HL,*q,"#cfcfcf") for q in((yi,yo),(-yo,-yi))]
    for x in(-36,38): R(a,x-6,x+6,-8,8,"w",zorder=1.5)
    c=W["cable_cut"]; R(a,c[0],W["panel_x"]-W["panel_t"],-c[1],c[1],"w",zorder=1.5)
    for x in(-81.5,81.5): R(a,x-2.5,x+2.5,-8,8,"none","#8a5a20",ls=":",lw=2.2,zorder=12)
    for x in F["cable_rib"]["x"]:
        t=F["cable_rib"]["t"]; u,v=F["cable_rib"]["y"]; R(a,x-t/2,x+t/2,-yi,yi,"#8fa3b8",zorder=11,alpha=.45); [R(a,x-t/2,x+t/2,*q,"#5d7287",zorder=13) for q in((-yi,-v),(-u,u),(v,yi))]
    for x in(-44,44): R(a,x-6,x+6,-yi,yi,"none","#999",ls=":",lw=1.6,zorder=2)
    R(a,K["x0"],K["x0"]+K["len"],-K["w"]/2,K["w"]/2,"#9fdcbc",alpha=.75,zorder=3); R(a,K["x0"]-1.3,K["x0"]+5,-4,4,"#bbb",zorder=3.1); T(a,K["x0"]+1.8,0,"USB",11,rotation=90)
    [a.plot([nozka(n)[0]],[nozka(n)[1]*SK],"o",ms=4,color="#c9a227",mec="#6b5510",mew=.6,zorder=3.2) for n in range(1,41)]
    R(a,E["x0"],E["x0"]+E["len"],-E["w"]/2,E["w"]/2,"#f7c98a",zorder=3); T(a,E["x0"]+11.5,-1.2,"przetwornica\n5 V",13,zorder=14); R(a,D["x0"],D["x0"]+D["len"],-D["w"]/2,D["w"]/2,"#e3b5e8",zorder=3); T(a,D["x0"]+14,0,"sterownik\nsilników",15)
    R(a,HL+6,HL+8,-22.5,22.5,"#3d7fc0",zorder=3); R(a,HL+8,HL+15,-21.5,21.5,"#cfe0f5",zorder=3); T(a,HL+11.5,0,"HC-SR04",15,rotation=90)
    a.set_title(tyt,fontsize=22,pad=10); a.set_xlim(-131,137); a.set_ylim(-32*SK,28*SK); a.set_aspect("equal"); a.axis("off")
# ------------------------------------------------ 1. tasmy sygnalowe
a=ax[0]; tlo(a,"1. TAŚMY: sygnały, 5 V i masa czujników"); xs=F["cable_rib"]["x"][0]; p0,dp=-8.5,.6
kol=[(20,SY),(19,SY),(18,MA),(15,SY2),(13,MA),(14,SY2),(13,MA),(12,SY),(10,SY),(9,SY),(5,SY),(4,SY)]; Y=[p0+dp*i for i in range(12)]      # od brzegu do srodka: pierwsze odchodza nozki najblizej przegrodki, bez krzyzowania
def start(n,y): x=nozka(n)[0]; return [(x,-8.9),(x,y)]
X0=[]
for i,((n,c),y) in enumerate(zip(kol,Y)):
    s=start(n,y); kon(a,*s[0],c)
    if i<3: g=-11.9+.75*i; L(a,s+[(-50+i,y),(-50+i,g),(HL+5.5,g)],c); kon(a,HL+6,g,c)
    elif i<5: u=-40.5+1.3*(i-3); L(a,s+[(u,y)],c); L(a,[(u,y),(u,-6.2+.6*(i-3)),(-12+1.3*(i-3),-6.2+.6*(i-3)),(-12+1.3*(i-3),-13)],c,dol=True); kon(a,-12+1.3*(i-3),-13.2,c)
    elif i<7: u=-38+1.3*(i-5); L(a,s+[(u,y)],c); L(a,[(u,y),(u,11.2-.7*(i-5)),(10+1.3*(i-5),11.2-.7*(i-5)),(10+1.3*(i-5),13)],c,dol=True); kon(a,10+1.3*(i-5),13.2,c)
    else: j=i-7; g=-8.6+.6*j; L(a,s+[(-28+1.1*j,y),(-28+1.1*j,g),(D["x0"]+.6,g)],c); kon(a,D["x0"]+.8,g,c)
xb=E["x0"]+1.2
L(a,[(xb,-4.6),(-23,-4.6),(-23,-9.65),(HL+5.5,-9.65)],CE,z=9.5); kon(a,HL+6,-9.65,CE); kon(a,xb,-4.6,CE)      # 5 V sonaru
L(a,[(xb,-3),(-33,-3)],CE,z=9.5); L(a,[(-33,-3),(-33,-5),(-9.4,-5),(-9.4,-13)],CE,dol=True); kon(a,-9.4,-13.2,CE); kon(a,xb,-3,CE)
L(a,[(xb,-1.4),(-34.5,-1.4)],CE,z=9.5); L(a,[(-34.5,-1.4),(-34.5,9.8),(12.6,9.8),(12.6,13)],CE,dol=True); kon(a,12.6,13.2,CE); kon(a,xb,-1.4,CE)
x39,x38=nozka(39)[0],nozka(38)[0]; L(a,[(xb,2.6),(-25,2.6),(-25,5.8),(x39,5.8),(x39,8.9)],CE); L(a,[(xb,4.6),(-26.5,4.6),(-26.5,6.7),(x38,6.7),(x38,8.9)],MA); [kon(a,*q) for q in((xb,2.6,CE),(x39,8.9,CE),(xb,4.6,MA),(x38,8.9,MA))]
R(a,-48.5,-42.5,5.3,6.3,"#333",zorder=15); R(a,-47.8,-46.8,5.3,6.3,"#ddd",zorder=16)      # dioda, pasek od strony Pico
R(a,-12.8,-8.6,-15.6,-14,"#d00",zorder=5); R(a,9.2,13.4,14,15.6,"#d00",zorder=5)
d=lambda *q:f"{DL[q]} mm"
# oporniki: korpus 6,3 x 2,4 mm (0,25 W)
V3="#0a9a50"; nx=lambda n:nozka(n)[0]
def opor(x0,x1,y0,y1): R(a,x0,x1,y0,y1,"#f3dfb0","k",lw=1.8,zorder=22)
for n in(14,15): L(a,[(nx(n),-8.9),(nx(n),5)],"#777",2.4,z=21); opor(nx(n)-1.05,nx(n)+1.05,-1.2,4.4)
L(a,[(nx(15),5),(nx(36),5),(nx(36),8.9)],V3,z=21); kon(a,nx(36),8.9,V3); [kon(a,nx(n),5,V3) for n in(14,15)]
L(a,[(nx(18),-8.9),(nx(18),-11.4),(nx(20),-11.4),(nx(20),-8.9)],"#777",2.4,z=21); opor(nx(18)+.3,nx(20)-.3,-12.4,-10.4)
opor(-33,-26.7,-13.2,-11.5)
etyk(a,"2 × 10 kΩ: od GP10 (14) i GP11 (15)\ndo 3V3 OUT (36), nad płytką Pico",(nx(14)-.8,3.4),(-104,24),V3)
etyk(a,"2 kΩ: między GP15 (20)\na GND (18)",(nx(19),-12.2),(-109,-25.5),"#8a6a20"); etyk(a,"1 kΩ: w żyle Echo",(-29.8,-12.9),(-19,-19.8),"#8a6a20")
etyk(a,"T1: 5 żył, "+d("Pico GP2, GP3","sterownik AIN1, AIN2")+"\nGP2, GP3, GP6, GP7, GP9 → sterownik",(-7,-7.4),(-56,-25.5),SY)
etyk(a,"T2: 4 żyły, "+d("Pico GND (18)","HC-SR04 GND")+"\nGND (18), Trig GP14, Echo GP15 od Pico;\n5 V dołącza przy przetwornicy",(66,-10.8),(82,-25.5),SY)
etyk(a,"T3: Hall prawy, 3 żyły, "+d("Pico GND (13)","Hall prawy GND")+"\n5 V, GND (13), OUT GP11",(-11,-15),(12,-25.5),SY2)
etyk(a,"T4: Hall lewy, 3 żyły, "+d("Pico GND (13)","Hall lewy GND")+"\n5 V, GND (13), OUT GP10",(11.3,15),(62,24),SY2)
etyk(a,"T5: zasilanie Pico, 2 żyły, "+d("przetwornica VOUT","Pico VSYS (39), z diodą po drodze")+"\n5 V przez diodę → VSYS (39), GND (38)",(-64,6.3),(-43,24),CE)
etyk(a,"dioda, paskiem do Pico",(-44.5,6.3),(-24,18.6),"#333"); etyk(a,"otwór: Halle schodzą\npod pokład",(-39.5,3),(9,24),"#666"); etyk(a,"przegródka",(xs,13),(-73,18.6),"#5d7287"); etyk(a,"przegródka",(F["cable_rib"]["x"][1],13),(106,24),"#5d7287")
# ------------------------------------------------ 2. zasilanie i silniki
a=ax[1]; tlo(a,"2. ZASILANIE (osobne przewody 0,5 mm²) I SILNIKI (taśma, żyły połączone po 2)"); G=5.5
L(a,[(-81.5,3),(-24,3),(-24,3.4),(xb,3.4)],MA,G); L(a,[(-81.5,5),(-28,5),(-28,7.6),(D["x0"]-2,7.6),(D["x0"]-2,7),(D["x0"]+.8,7)],MA,G); kon(a,xb,3.4,MA); kon(a,D["x0"]+.8,7,MA); [kon(a,-81.5,y,MA) for y in(3,5)]
R(a,51,75,-6.5,4.5,"#e8e8e8","#333",lw=2,zorder=9); T(a,63,-1,"BEZPIECZNIK\n3 A",15); L(a,[(81.5,-1),(75,-1)],CE,G); kon(a,81.5,-1,CE)
xw=W["panel_x"]-W["thread_len"]-W["body_len"]-W["tab_len"]; R(a,xw,W["panel_x"],-5.5,5.5,"none","#c03030",ls="--",lw=1.8,zorder=5); R(a,W["panel_x"],W["panel_x"]+3,-7.7,7.7,"#d03030",zorder=2)
L(a,[(51,-1),(47.5,-1),(47.5,5.7),(110,5.7),(110,1.6),(115,1.6)],CE,G); L(a,[(115,1.6),(xw,1.6)],CE,G,True)
rd=D["x0"]+D["len"]; L(a,[(117.5,-1.6),(117.5,7.8),(33,7.8),(33,5.5),(rd-.8,5.5)],"#ff5a5a",G); L(a,[(119.5,-3),(119.5,9.9),(-22.8,9.9),(-22.8,5.4),(xb,5.4)],"#ff5a5a",G); L(a,[(117.5,-1.6),(xw,-1.6)],"#ff5a5a",G,True); L(a,[(119.5,-3),(xw,-3)],"#ff5a5a",G,True); kon(a,rd-.8,5.5,CE); kon(a,xb,5.4,CE)
for i in range(4):
    o=.7*i; c=MO if i<2 else "#8a5200"; L(a,[(D["x0"]+.8,-7.6+o),(-37.5+1.2*i,-7.6+o)],c); L(a,[(-37.5+1.2*i,-7.6+o),(-37.5+1.2*i,-3.6+o),(-109,-3.6+o)],c,dol=True)
    L(a,[(rd-.8,-7+o),(36+1.2*i,-7+o)],c); L(a,[(36+1.2*i,-7+o),(36+1.2*i,-11.6+o),(109,-11.6+o)],c,dol=True)
for x0,x1,y0,y1 in((-110,-46,-yi+9.2,yi),(46,110,-yi,yi-9.2)): R(a,x0,x1,y0,y1,"none","#b59a00",ls="--",lw=1.6,zorder=1.6)
etyk(a,"minus ogniw ze szczeliny tacy, 2 osobne przewody:\nprzetwornica GND "+d("ogniwo 2 (−)","przetwornica GND")+", sterownik GND "+d("ogniwo 2 (−)","sterownik GND"),(-68,5.4),(-85,24),MA)
etyk(a,"wyłącznik → przetwornica VIN "+d("wyłącznik","przetwornica VIN")+"\nwyłącznik → sterownik VM "+d("wyłącznik","sterownik VM"),(33,10.2),(15,24),"#ff5a5a")
etyk(a,"bezpiecznik → wyłącznik\n"+d("bezpiecznik","wyłącznik"),(92,6.6),(85,24),CE); etyk(a,"plus ogniw\nze szczeliny tacy",(81.5,-1.5),(87,-25.5),CE); etyk(a,"wyłącznik\n(pod pokładem)",(112,-5),(118,-25.5),"#c03030")
etyk(a,"T6: silnik lewy, 4 żyły, "+d("sterownik AOUT1, AOUT2","silnik lewy (z tyłu)")+"\nAOUT1 = 2 żyły, AOUT2 = 2 żyły; otworem pod pokład",(-75,-3.9),(-82,-25.5),MO)
etyk(a,"T7: silnik prawy, 4 żyły, "+d("sterownik BOUT1, BOUT2","silnik prawy (z przodu)")+"\nBOUT1 = 2 żyły, BOUT2 = 2 żyły; otworem pod pokład",(50,-11.8),(24,-25.5),MO)
for q in ax[:2]: q.annotate("",(-104,-30.5*SK),(-128,-30.5*SK),arrowprops=dict(arrowstyle="-|>",lw=2.8)); T(q,-96,-30.5,"PRZÓD",17)
# ------------------------------------------------ 3. przekroj przez przegrodki
a=ax[2]; e=F["cable_rib"]; h=e["slot_h"]; u,v=e["y"]; a.set_title("3. PRZEKRÓJ PRZEZ SZCZELINY, patrząc do przodu (z lewej strona lewa); taśma 1,27 mm na żyłę",fontsize=20,pad=8)
def przek(x,t,war):
    a.add_patch(Rectangle((x-yi,0),2*yi,h+e["top"],fc="#8fa3b8",ec="#444")); a.add_patch(Rectangle((x-yi,-2.5),2*yi,2.5,fc="#e4eaf1",ec="#444")); a.text(x,h+e["top"]+1.3,t,fontsize=17,ha="center",va="center")
    a.add_patch(plt.Polygon([(x-v,0),(x-u,0),(x-u,h),(x-v+h,h)],fc="w",ec="#444")); a.add_patch(plt.Polygon([(x+u,0),(x+v,0),(x+v,h),(x+u+h,h)],fc="w",ec="#444"))
    for y,z,n,c,t in war:      # y = lewy brzeg na rysunku
        if n: [a.add_patch(Circle((x+y+1.27*(i+.5),z+.5),.5,fc=c,ec="k",lw=.8,zorder=5)) for i in range(n)]; a.text(x+y+1.27*n/2,-3.6,t,fontsize=13,ha="center",va="center") if z==0 else None
        else: a.add_patch(Circle((x+y+1,1.02),1,fc=c,ec="k",lw=1,zorder=5)); a.text(x+y+1,-3.6,t,fontsize=13,ha="center",va="center")
przek(-24,"przegródka przy Pico",[(-11.2,0,2,CE,"T5"),(-7.4,0,0,MA,"−"),(-4.6,0,0,MA,"−"),(1.9,0,5,SY,"T1"),(8.9,0,2,SY2,"T3"),(4.6,1.05,2,SY2,""),(7.7,1.05,3,SY,"")])
a.text(-24+7.6,-5.2,"na nich druga warstwa: T4 i T2",fontsize=13,ha="center",va="center")
przek(18,"przegródka z przodu",[(-10.5,0,0,CE,"+"),(-7.5,0,0,"#ff5a5a","VIN"),(-4.5,0,0,"#ff5a5a","VM"),(4.5,0,4,SY,"T2")])
a.set_xlim(-46,46); a.set_ylim(-6.3,7); a.set_aspect("equal"); a.axis("off")
fig.suptitle("ANT, układ taśm na pokładzie, widok z góry (szerokość rozciągnięta 2,5 raza, żyły narysowane schematycznie)",fontsize=25,y=.905)
fig.text(.5,.093,"Linia ciągła: na pokładzie. Linia przerywana: pod pokładem. Kropkowane prostokąty: szczeliny w tacy ogniw i jej bloki nad pokładem (3 mm miejsca).\nKolejność pól na przetwornicy i sterowniku odczytać z nadruku na płytkach; na szkicu jest umowna. Długości są z zapasem 30 mm. Oporniki i diodę osłonić koszulką termokurczliwą.",ha="center",fontsize=16.5)
plt.savefig(H/"uklad_tasm.png",dpi=66,bbox_inches="tight",facecolor="w"); print("WYNIK uklad_tasm.png")
