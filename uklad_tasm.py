"""Szkic od gory: jak ulozyc tasmy i przewody na pokladzie (uklad_tasm.png). Polozenia z params.json, dlugosci z dlugosci_kabli.py. Os y rozciagnieta 2,5 raza."""
import json, pathlib, re, sys; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Ellipse
sys.path.insert(0,str(H/"08_program/pico")); from dlugosci_kabli import DL, nozka; import config as C
P=json.loads((H/"params.json").read_text(encoding="utf-8")); F,B,W,K,D,E,S=[P[k] for k in("platform","body","switch","pico","driver","buck","sonar")]
SK=2.5; yi,yo,HL=B["wall_y"],B["wall_y"]+B["wall_t"],B["half_len"]; CE="#d00000"; MA="#222222"; SY="#1f6fd0"; SY2="#7a30b0"; MO="#e08a00"
fig,ax=plt.subplots(2,2,figsize=(44,26),gridspec_kw=dict(width_ratios=[1,1],hspace=.08,wspace=.03,left=.01,right=.99,top=.92,bottom=.06))
def R(a,x0,x1,y0,y1,fc,ec="#555",**k): a.add_patch(Rectangle((x0,y0*SK),x1-x0,(y1-y0)*SK,fc=fc,ec=ec,**{"lw":1.3,"zorder":1,**k}))
def T(a,x,y,t,s=15,c="k",**k): a.text(x,y*SK,t,fontsize=s,color=c,**{"ha":"center","va":"center","zorder":30,"clip_on":True,**k})
def L(a,p,c,lw=3.4,dol=False,z=10): a.plot([q[0] for q in p],[q[1]*SK for q in p],color=c,lw=lw,ls=(0,(2.2,1.3)) if dol else "-",zorder=4 if dol else z,solid_joinstyle="round",solid_capstyle="round")
def kon(a,x,y,c): a.plot([x],[y*SK],"o",ms=7,color=c,mec="k",mew=.8,zorder=20)
def etyk(a,t,xy,poz,c): a.annotate(t,(xy[0],xy[1]*SK),(poz[0],poz[1]*SK),fontsize=17,ha="center",va="center",zorder=40,arrowprops=dict(arrowstyle="-|>",lw=1.8,color=c,shrinkB=2),bbox=dict(fc="w",ec=c,lw=2.2,pad=5))
def nr(a,*n): [T(a,nozka(k)[0],-10 if k<=20 else 10,str(k),9.5,weight="bold",zorder=35) for k in n]      # numery nozek Pico przy kropkach
def pole(a,x,y,t,prawo=True): T(a,x+(1.1 if prawo else -1.1),y,t,11.5,ha="left" if prawo else "right",weight="bold",zorder=35)      # nazwa pola plytki przy kropce
def pin(a,p,c):      # kropka i nazwa pola sterownika
    x,y=D["x0"]+D["pads"][p][0],D["pads"][p][1]; kon(a,x,y,c)
    if abs(y)<6: T(a,x+1.1,y,p[-1],17,ha="left",weight="bold",zorder=35); T(a,x+1.1,.55,"VMotor",11,ha="left",weight="bold",zorder=35)
    else: T(a,x,y+(.8 if y<0 else -.8),p,11,rotation=90,va="bottom" if y<0 else "top",weight="bold",zorder=35)
    return x,y
def wlot(a,q): R(a,q[0],q[0]+F["cable_slit"],*((q[3],yi) if q[3]>0 else (-yi,q[2])),"w",zorder=1.55)
def tlo(a,tyt):
    R(a,-HL,W["panel_x"],-yi,yi,"#e4eaf1"); [R(a,-HL,HL,*q,"#cfcfcf") for q in((yi,yo),(-yo,-yi))]
    for q in F["cable_hole"].values():
        if isinstance(q,list): R(a,*q,"w",zorder=1.5); wlot(a,q)
    c=W["cable_cut"]; R(a,c[0],W["panel_x"]-W["panel_t"],-c[1],c[1],"w",zorder=1.5)
    fu=P["fuse"]; q=fu["deck_wire"]; R(a,*q,"w",zorder=1.5); wlot(a,q); a.add_patch(Ellipse((fu["x"],0),fu["deck_hole_d"],fu["deck_hole_d"]*SK,fc="w",ec="#555",lw=1.3,zorder=1.6)); a.add_patch(Ellipse((fu["x"],0),fu["body_d"],fu["body_d"]*SK,fc="#555",ec="k",lw=1.3,zorder=3)); T(a,fu["x"],0,"FUSE",10,"w")
    for x in F["cable_rib"]["x"]+F["cable_rib"]["half"]:
        t=F["cable_rib"]["t"]; u,v=F["cable_rib"]["y"]; pol=x in F["cable_rib"]["half"]; R(a,x-t/2,x+t/2,-yi,u if pol else yi,"#8fa3b8",zorder=11,alpha=.45); [R(a,x-t/2,x+t/2,*q,"#5d7287",zorder=13) for q in((-yi,-v),(-u,u),(v,yi))[:2 if pol else 3]]; [R(a,x-t/2,x+t/2,s*(u+v)/2-F["cable_slit"]/2,s*(u+v)/2+F["cable_slit"]/2,"w",zorder=11.5,alpha=.75) for s in((-1,) if pol else (-1,1))]
    for x in(-44,44): R(a,x-6,x+6,-yi,yi,"none","#999",ls=":",lw=1.6,zorder=2)
    R(a,K["x0"],K["x0"]+K["len"],-K["w"]/2,K["w"]/2,"#9fdcbc",alpha=.75,zorder=3); R(a,K["x0"]-1.3,K["x0"]+5,-4,4,"#bbb",zorder=3.1); T(a,K["x0"]+1.8,0,"USB",11,rotation=90)
    [a.plot([nozka(n)[0]],[nozka(n)[1]*SK],"o",ms=4,color="#c9a227",mec="#6b5510",mew=.6,zorder=3.2) for n in range(1,41)]
    R(a,E["x0"],E["x0"]+E["len"],-E["w"]/2,E["w"]/2,"#f7c98a",zorder=3); T(a,E["x0"]+12.5,0,"przetwornica\n5 V",13,zorder=14,rotation=90); [a.plot([E["x0"]+x],[y*SK],"o",ms=5.5,color="w",mec="#6b5510",mew=1.4,zorder=3.2) for x,y in E["pads"].values()]; R(a,D["x0"],D["x0"]+D["len"],-D["w"]/2,D["w"]/2,"#e3b5e8",zorder=3); T(a,D["x0"]+16,-1.4,"sterownik\nsilników",14)
    [a.plot([D["x0"]+x],[y*SK],"o",ms=5.5,color="w",mec="#6b5510",mew=1.4,zorder=3.2) for x,y in D["pads"].values()]; [a.plot([D["x0"]+D["len"]/2+s*D["hole_dx"]/2],[D["hole_y"]*SK],"o",ms=12,color="w",mec="#555",zorder=3.2) for s in(-1,1)]
    R(a,HL+6,HL+8,-22.5,22.5,"#3d7fc0",zorder=3); R(a,HL+8,HL+15,-21.5,21.5,"#cfe0f5",zorder=3); T(a,HL+11.5,0,"HC-SR04",15,rotation=90)
    a.set_title(tyt,fontsize=22,pad=10); a.set_xlim(-131,137); a.set_ylim(-32*SK,28*SK); a.set_aspect("equal"); a.axis("off")
# ------------------------------------------------ 1. tasmy sygnalowe
a=ax[0,0]; tlo(a,"1. TAŚMY: sterownik, czujnik odległości i zasilanie Pico"); xs=F["cable_rib"]["x"][0]; p0,dp=-8.5,.6
kol=[(20,SY),(19,SY),(18,MA),(9,SY),(4,SY),(5,SY),(6,SY),(7,SY)]; Y=[p0+dp*i for i in(0,1,2,7,8,9,10,11)]      # od brzegu do srodka: pierwsze odchodza nozki najblizej przegrodki; nozki 4-7 krzyzuja sie, bo tasma jest zagieta o 90 st.
def start(n,y): x=nozka(n)[0]; return [(x,-8.9),(x,y)]
WEJ={nozka_gp:p for nozka_gp,p in((9,"BIN1"),(4,"BIN2"),(5,"SLP"),(6,"AIN2"),(7,"AIN1"))}; GP={4:2,5:3,6:4,7:5,9:6}
assert {GP[n]:p for n,p in WEJ.items()}=={C.RIGHT_IN1:"AIN1",C.RIGHT_IN2:"AIN2",C.LEFT_IN1:"BIN1",C.LEFT_IN2:"BIN2",C.DRIVER_ENABLE:"SLP"},"BLAD: piny sterownika niezgodne z config.py"
for i,((n,c),y) in enumerate(zip(kol,Y)):
    s=start(n,y); kon(a,*s[0],c)
    if i<3: g=-11.9+.75*i; L(a,s+[(-50+i,y),(-50+i,g),(HL+5.5,g)],c); kon(a,HL+6,g,c)
    else: j=i-3; g=-9.1+.5*j; q=pin(a,WEJ[n],c); L(a,s+[(-28+1.1*j,y),(-28+1.1*j,g),(q[0],g),q],c)
xb=E["x0"]+E["pads"]["VOUT"][0]; yV,yG,yI=[E["pads"][k][1] for k in("VOUT","GND","VIN")]; xv=-22.7      # xv: rozgalezienie 5 V
zx,zy=[nozka(4)[0],nozka(7)[0]],[Y[4],Y[7]]; q=.3; a.plot([zx[0]-q*(zx[1]-zx[0]),zx[1]+q*(zx[1]-zx[0])],[SK*(zy[0]-q*(zy[1]-zy[0])),SK*(zy[1]+q*(zy[1]-zy[0]))],color="k",lw=2.6,ls=(0,(3,1.5)),zorder=21)      # linia zagiecia T1
etyk(a,"zagięcie\ntaśmy T1",(sum(zx)/2,Y[7]+.3),(-112,17.6),"k")
zx=[D["x0"]+D["pads"][k][0] for k in("BIN1","AIN1")]; zy=[-9.1,-7.1]; q=.2; a.plot([zx[0]-q*(zx[1]-zx[0]),zx[1]+q*(zx[1]-zx[0])],[SK*(zy[0]-q*(zy[1]-zy[0])),SK*(zy[1]+q*(zy[1]-zy[0]))],color="k",lw=2.6,ls=(0,(3,1.5)),zorder=21)      # drugie zagiecie, przy sterowniku
etyk(a,"drugie zagięcie\ntaśmy T1",(zx[1]+2,-7.2),(47,-19.8),"k")
L(a,[(xb,yV),(xv,yV),(xv,-9.65),(HL+5.5,-9.65)],CE,z=9.5); kon(a,HL+6,-9.65,CE); kon(a,xv,yV,CE)      # 5 V sonaru
x39,x38=nozka(39)[0],nozka(38)[0]; L(a,[(xb,yV),(xv,yV),(xv,5.8),(x39,5.8),(x39,8.9)],CE); L(a,[(xb,yG),(-21.5,yG),(-21.5,6.7),(x38,6.7),(x38,8.9)],MA); [kon(a,*q) for q in((xb,yV,CE),(x39,8.9,CE),(xb,yG,MA),(x38,8.9,MA))]
R(a,-48.5,-42.5,5.3,6.3,"#333",zorder=15); R(a,-47.8,-46.8,5.3,6.3,"#ddd",zorder=16)      # dioda, pasek od strony Pico
d=lambda *q:f"{DL[q]} mm"
# oporniki: korpus 6,3 x 2,4 mm (0,25 W)
nx=lambda n:nozka(n)[0]
def opor(x0,x1,y0,y1): R(a,x0,x1,y0,y1,"#f3dfb0","k",lw=1.8,zorder=22)
L(a,[(nx(18),-8.9),(nx(18),-11.4),(nx(20),-11.4),(nx(20),-8.9)],"#777",2.4,z=21); opor(nx(18)+.3,nx(20)-.3,-12.4,-10.4)
opor(-16,-9.7,-13.2,-11.5)
etyk(a,"2 kΩ: między GP15 (20)\na GND (18)",(nx(19),-12.2),(-109,-25.5),"#8a6a20"); etyk(a,"1 kΩ: w żyle Echo",(-12.8,-12.9),(-15,-19.8),"#8a6a20")
etyk(a,"T1: 5 żył, "+f"{max(v for k,v in DL.items() if k[0] in {f'Pico GP{g}' for g in GP.values()})} mm"+"\nGP2–GP5 i GP6 → sterownik\nkolejność od ścianki: GP6, 2, 3, 4, 5",(-7,-8.4),(-56,-25.5),SY)
etyk(a,"T2: 4 żyły, "+d("Pico GND (18)","HC-SR04 GND")+"\nGND (18), Trig GP14, Echo GP15 od Pico;\n5 V dołącza przy przetwornicy",(66,-10.8),(82,-25.5),SY)
etyk(a,"T5: zasilanie Pico, 2 żyły, "+d("przetwornica VOUT","Pico VSYS (39), z diodą po drodze")+"\n5 V przez diodę → VSYS (39), GND (38)",(-64,6.3),(-43,24),CE)
etyk(a,"dioda, paskiem do Pico",(-44.5,6.3),(-24,18.6),"#333"); etyk(a,"przegródka",(xs,13),(-73,18.6),"#5d7287"); etyk(a,"przegródka",(F["cable_rib"]["x"][1],13),(92,24),"#5d7287"); etyk(a,"półprzegródka",(F["cable_rib"]["half"][0],-1),(42,24),"#5d7287")
nr(a,4,5,6,7,9,18,19,20,38,39); pole(a,xb,yV,"VOUT"); pole(a,xb,yG,"GND")
# ------------------------------------------------ 2. czujniki Halla: tasmy T3 i T4
NOZ={int(a):int(b) for a,b in re.findall(r"^\| GP(\d+) \| (\d+) \| [^|]+ \| Hall",(H/"podłączenia.md").read_text(encoding="utf-8"),re.M)}; assert set(NOZ)=={C.LEFT_HALL,C.RIGHT_HALL},"BLAD: niezgodne piny Halli"
a=ax[0,1]; tlo(a,"2. TAŚMY CZUJNIKÓW HALLA (tylna część pokładu)"); a.set_xlim(-131,60); nl,np_=NOZ[C.LEFT_HALL],NOZ[C.RIGHT_HALL]
# kolejnosc nozek czujnika z gory: napis do kola (na zewnatrz), wiec prawy od tylu 1-2-3, lewy od tylu 3-2-1
for nn,y,u,yk,xk,yh,c in((13,-7.6,-26.6,-7.6,-10,-13,MA),(np_,-6.8,-26.6,-6.8,-8.4,-13,SY2),(13,-6,-26.9,10.6,10,13,MA),(nl,-5.3,-27.7,11.6,8.4,13,SY2)):
    s=[(nx(nn),-8.9),(nx(nn),y)]; kon(a,*s[0],c); L(a,s+[(u,y)],c); L(a,[(u,y),(u,yk),(xk,yk),(xk,yh)],c,dol=True); kon(a,xk,yh,c)
for y,u,yk,xk,yh in((-5.7,-25.4,-8.4,-11.6,-13),(-5.7,-25.4,9.6,11.6,13)):
    L(a,[(xb,yV),(xv,yV),(xv,y),(u,y)],CE); L(a,[(u,y),(u,yk),(xk,yk),(xk,yh)],CE,dol=True); kon(a,xb,yV,CE); kon(a,xk,yh,CE)
for s in(-1,1): R(a,s*10-2.4,s*10+2.4,min(s*14,s*15.6),max(s*14,s*15.6),"#d00",zorder=5)
V3="#0a9a50"
for k in(nl,np_): L(a,[(nx(k),-8.9),(nx(k),5)],"#777",2.4,z=21); opor(nx(k)-1.05,nx(k)+1.05,-1.2,4.4); kon(a,nx(k),5,V3)
L(a,[(nx(np_),5),(nx(36),5),(nx(36),8.9)],V3,z=20); kon(a,nx(36),8.9,V3)
etyk(a,f"2 × 10 kΩ: od GP{C.LEFT_HALL} ({nl}) i GP{C.RIGHT_HALL} ({np_})\ndo 3V3 OUT (36), nad płytką Pico",(nx(nl)-.8,3.4),(-100,24),V3)
etyk(a,"otwór: taśmy schodzą\npod pokład",(-26.5,-5.2),(-36,24),"#666"); etyk(a,"5 V z przetwornicy dołącza\ndo taśm przy otworze",(-25.2,-5.8),(-62,-25.5),CE)
etyk(a,f"T4: Hall LEWY, 3 żyły, {d('Pico GND (13)','Hall lewy GND')}\nna szkicu od lewej:\nOUT GP{C.LEFT_HALL}, GND (13), 5 V",(10,15.2),(28,24),SY2)
etyk(a,f"T3: Hall PRAWY, 3 żyły, {d('Pico GND (13)','Hall prawy GND')}\nna szkicu od lewej:\n5 V, GND (13), OUT GP{C.RIGHT_HALL}",(-10,-15.2),(18,-25.5),SY2)
nr(a,13,nl,np_,36); pole(a,xb,yV,"VOUT"); kon(a,-25.4,-5.7,CE)
for x,k in((-11.6,1),(-10,2),(-8.4,3),(8.4,3),(10,2),(11.6,1)): T(a,x,-14.8 if x<0 else 14.8,str(k),11.5,"w",weight="bold")
# ------------------------------------------------ 3. zasilanie i silniki
a=ax[1,0]; tlo(a,"3. ZASILANIE (osobne przewody 0,5 mm²)"); G=5.5
L(a,[(-81.5,11.8),(-81.5,3),(-24,3),(-24,yG),(xb,yG)],MA,G); L(a,[(-77.5,11.8),(-77.5,5),(-25,5),(-25,7.2),(-.8,7.2),(-.8,2.3),pin(a,"VMotor −",MA)],MA,G); kon(a,xb,yG,MA); [kon(a,x,11.8,MA) for x in(-81.5,-77.5)]
fx=P["fuse"]["x"]; L(a,[(82.6,10.6),(82.6,6),(fx+3,3)],CE,G); kon(a,82.6,10.6,CE); kon(a,fx+3,3,CE)
xw=W["panel_x"]-W["thread_len"]-W["body_len"]-W["tab_len"]; R(a,xw,W["panel_x"],-5.5,5.5,"none","#c03030",ls="--",lw=1.8,zorder=5); R(a,W["panel_x"],W["panel_x"]+3,-7.7,7.7,"#d03030",zorder=2)
L(a,[(fx+2,-3.5),(xw+1,-3.5)],CE,G,True); kon(a,fx+2,-3.5,CE); kon(a,xw+1,-3.5,CE)
L(a,[(xw+1,1.5),(90,1.5),(90,9.3),(79.5,9.3),(79.5,10.5)],"#ff5a5a",G,True); L(a,[(xw+1,3.2),(92,3.2),(92,8.3),(77,8.3),(77,10.5)],"#ff5a5a",G,True); L(a,[(79.5,10.5),(79.5,11.1),(1.2,11.1),(1.2,-1.2),pin(a,"VMotor +",CE)],"#ff5a5a",G); L(a,[(77,10.5),(77,11.9),(-22.3,11.9),(-22.3,yI),(xb,yI)],"#ff5a5a",G); kon(a,xb,yI,CE); [kon(a,xw+1,y,CE) for y in(1.5,3.2)]
for x,y,t,p in((xb,yG,"GND",1),(xb,yI,"VIN",1)): pole(a,x,y,t,p)
etyk(a,"minus ogniw z 2 okrągłych otworów tacy:\nprzetwornica GND "+d("ogniwo 2 (−)","przetwornica GND")+", sterownik VMotor − "+d("ogniwo 2 (−)","sterownik VMotor −"),(-77.5,11),(-85,24),MA)
etyk(a,"wyłącznik → przetwornica VIN "+d("wyłącznik","przetwornica VIN")+"\nwyłącznik → sterownik VMotor + "+d("wyłącznik","sterownik VMotor +"),(33,12.1),(10,24),"#ff5a5a")
etyk(a,"bezpiecznik → wyłącznik\n"+d("bezpiecznik","wyłącznik"),(90,-3.7),(62,-25.5),CE); etyk(a,"plus ogniw z otworu tacy\n→ dół oprawki "+d("ogniwo 1 (+), przedni koszyk","bezpiecznik"),(82.6,11.2),(88,24),CE); etyk(a,"wyłącznik\n(pod pokładem)",(112,-5),(118,-25.5),"#c03030")
# ------------------------------------------------ 4. silniki
a=ax[1,1]; tlo(a,"4. SILNIKI (taśma, 4 żyły na silnik, połączone po 2)")
for sx,yc,nazwa in((-1,yi-4.6,"SILNIK LEWY"),(1,4.6-yi,"SILNIK PRAWY")):      # sx=-1: tyl robota, kanal B; 1: przod, kanal A
    k="B" if sx<0 else "A"; x0,x1=sorted((sx*46,sx*110)); R(a,x0,x1,yc-4.6,yc+4.6,"#5b8fd0","#1d4f91",ls="--",lw=2,zorder=3.5,alpha=.45); T(a,sx*74,10.8 if sx<0 else yc,nazwa+" (pod pokładem)",15,weight="bold")
    yk=(5.55,7.25) if sx<0 else (yc-2.55,yc+2.55)
    for i in range(4):      # dwie zyly na jedno pole; i=0 najblizej plytki
        o=.8*i; c=MO if i<2 else "#8a5200"; g=8.4+o; u=-33.3-.8*i if sx<0 else 31.3+.8*i; ye=((5.2,5.9,6.9,7.6) if sx<0 else (yc-2.95,yc-2.15,yc+2.15,yc+2.95))[i]; q=.35 if i%2 else -.35; x,y=pin(a,f"{k}OUT{1 if i<2 else 2}",c)
        L(a,[(x-sx*q,y),(x-sx*q,g),(u,g)],c); L(a,[(u,g),(u,ye),(sx*104,ye),(sx*104,yk[i//2])],c,dol=True)
    for s,c,m in((-1,MO,1),(1,"#8a5200",2)): kon(a,sx*104,yk[m-1],c); T(a,sx*106.2,yk[m-1],str(m),14,weight="bold",zorder=35)
etyk(a,"T6: silnik lewy, 4 żyły, "+d("sterownik BOUT1, BOUT2","silnik lewy (z tyłu)")+"\nBOUT1 → końcówka 1 (2 żyły)\nBOUT2 → końcówka 2 (2 żyły)",(-70,5.1),(-80,-25),MO)
etyk(a,"T7: silnik prawy, 4 żyły, "+d("sterownik AOUT1, AOUT2","silnik prawy (z przodu)")+"\nAOUT1 → końcówka 1 (2 żyły)\nAOUT2 → końcówka 2 (2 żyły)",(70,7.5-yi),(75,-25),MO)
etyk(a,"otwór tylny: T6\nschodzi pod pokład",(-34.5,6),(-50,24),"#666"); etyk(a,"otwór przedni: T7\nschodzi pod pokład",(32.5,6),(50,24),"#666")
for q in(ax[0,0],ax[1,0],ax[1,1]): q.annotate("",(-104,-30.5*SK),(-128,-30.5*SK),arrowprops=dict(arrowstyle="-|>",lw=2.8)); T(q,-96,-30.5,"PRZÓD",17)
fig.suptitle("ANT, układ taśm na pokładzie, widok z góry (szerokość rozciągnięta 2,5 raza, żyły narysowane schematycznie)",fontsize=25,y=.985)
fig.text(.5,.02,"Cyfry przy Pico: numery nóżek; przy czujnikach Halla: 1 = VCC (5 V), 2 = GND, 3 = OUT. Końcówki silników 1 i 2 wybrać dowolnie: jeśli koło kręci się w złą stronę, zamienić je miejscami. Linia ciągła: na pokładzie. Linia przerywana: pod pokładem. Kropkowane prostokąty: bloki tacy nad pokładem (3 mm miejsca). FUSE: korpus oprawki bezpiecznika. Białe rozcięcia: tędy wsuwa się polutowane taśmy.\nPola sterownika i przetwornicy narysowane tam, gdzie są na płytkach (przetwornica elementami do góry, opis pól ma od spodu). Długości są z zapasem 30 mm. Oporniki i diodę osłonić koszulką termokurczliwą.",ha="center",fontsize=16.5)
plt.savefig(H/"uklad_tasm.png",dpi=90,bbox_inches="tight",facecolor="w"); print("WYNIK uklad_tasm.png")
