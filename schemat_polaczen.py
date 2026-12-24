"""Schemat ideowy polaczen ANT -> schemat_polaczen.png. Numery GP z 08_program/pico/config.py, nozki z tabeli w podłączenia.md; niezgodnosc przerywa skrypt."""
import sys, re, pathlib; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H/"08_program/pico"))
from dlugosci_kabli import DL; import config as C, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
TAB={int(a):(int(b),t) for a,b,t in re.findall(r"^\| GP(\d+) \| (\d+) \| [^|]+ \| ([^|]+) \|",(H/"podłączenia.md").read_text(encoding="utf-8"),re.M)}
PINY={C.LEFT_IN1:"BIN1",C.LEFT_IN2:"BIN2",C.RIGHT_IN1:"AIN1",C.RIGHT_IN2:"AIN2",C.DRIVER_ENABLE:"SLP",C.LEFT_HALL:"Hall lewy",C.RIGHT_HALL:"Hall prawy",C.SONAR_TRIG:"Trig",C.SONAR_ECHO:"Echo"}
zle=[g for g in set(PINY)|set(TAB) if g not in PINY or g not in TAB or PINY[g] not in TAB[g][1]]; assert not zle,f"BLAD: niezgodne piny {zle}"
BAT,V5,V3,SYG,MOT,GND="#d02020","#e07800","#8a2be2","#1f5fbf","#1a8a3a","k"
fig,a=plt.subplots(figsize=(27,19)); T=lambda x,y,t,s=13,ha="center",va="center",c="k",**k:a.text(x,y,t,fontsize=s,ha=ha,va=va,color=c,zorder=9,**k)
def w(c,*p,lw=2.2): a.plot(*zip(*p),color=c,lw=lw,solid_capstyle="round",solid_joinstyle="round",zorder=3)
def dot(x,y,c): a.add_patch(Circle((x,y),.75,fc=c,ec=c,zorder=5))
def masa(x,y,d=3): w(GND,(x,y),(x,y-d)); [a.plot([x-q,x+q],[y-d-i*.8]*2,color="k",lw=2.4,zorder=4) for i,q in enumerate((2,1.3,.6))]
def flaga(x,y,t,c,d=3): w(c,(x,y),(x,y+d)); a.add_patch(Polygon([(x-1.1,y+d),(x+1.1,y+d),(x,y+d+1.8)],fc=c,ec=c,zorder=4)); T(x+1.7,y+d+.9,t,13,"left",c=c,weight="bold")
def uklad(x0,x1,y0,y1,t,yt,fc): a.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=fc,ec="k",lw=2,zorder=2)); T((x0+x1)/2,yt,t,14,weight="bold")
def opor(x,y,t,pion=False,l=7):
    q=l/2; a.add_patch(Rectangle((x-1.3,y-q),2.6,l,fc="w",ec="k",lw=2,zorder=6) if pion else Rectangle((x-q,y-1.3),l,2.6,fc="w",ec="k",lw=2,zorder=6)); T(x+2.2 if pion else x,y if pion else y+2.8,t,13,"left" if pion else "center")
pin=lambda x,y,t,s: T(x+(.8 if s=="l" else -.8),y,t,12.5,"left" if s=="l" else "right"); gp=lambda g:f"GP{g} ({TAB[g][0]})"
# zasilanie
for y,n in((119,"ogniwo 1"),(109,"ogniwo 2")): a.plot([8,16],[y+1]*2,color="k",lw=2.5,zorder=5); a.plot([10,14],[y-1]*2,color="k",lw=6,zorder=5,solid_capstyle="butt"); T(17,y,n+"\n18650",12.5,"left"); T(7.2,y+2.6,"+",16); T(7.2,y-2.6,"−",16)
w(BAT,(12,120),(12,134),(18,134),lw=3.5); w(GND,(12,118),(12,110),lw=3.5); w(GND,(12,108),(12,105),lw=3.5); masa(12,105,2)
a.add_patch(Rectangle((18,132.7),10,2.6,fc="w",ec="k",lw=2,zorder=6)); w(BAT,(18,134),(34,134),lw=3.5); a.plot([18,28],[134]*2,color="k",lw=1.5,zorder=7); T(23,138,"bezpiecznik 3 A"); [a.add_patch(Circle((x,134),.8,fc="w",ec="k",lw=2,zorder=6)) for x in(34.5,43.5)]; a.plot([35.2,43],[134.5,138],color="k",lw=2.5,zorder=6); T(39,141,"wyłącznik")
w(BAT,(44.3,134),(157,134),(157,106),lw=3.5); w(BAT,(59,134),(59,124),lw=3); dot(59,134,BAT); T(108,136.2,"6–8,4 V (za bezpiecznikiem i wyłącznikiem)",13,c=BAT,weight="bold")
uklad(46,72,106,124,"przetwornica\nPololu D24V10F5",113.5,"#fbe3c4"); T(59,122.4,"VIN",12.5); T(59,107.6,"GND",12.5); pin(72,117,"VOUT","r"); masa(59,106,2)
w(V5,(72,117),(83,117),(83,111)); dot(77,117,V5); flaga(77,117,"+5 V",V5); a.add_patch(Polygon([(81.3,111),(84.7,111),(83,107.8)],fc="k",ec="k",zorder=6)); a.plot([81.2,84.8],[107.6]*2,color="k",lw=3,zorder=6); T(86,109.4,"1N5819 (pasek od VSYS)",11.5,"left"); w(V5,(83,107.6),(83,100),(90,100))
# Pico
uklad(90,120,16,106,"Raspberry Pi\nPico W",64,"#d3efe0"); T(105,45,"(w nawiasie\nnumer nóżki)",11.5); pin(90,100,"VSYS (39)","l"); pin(90,93,"3V3 OUT (36)","l"); w(V3,(90,93),(79,93)); flaga(79,93,"+3,3 V",V3,2); T(105,17.6,"GND (38)",12.5); masa(105,16); T(105,104,"USB: tylko do programowania",10.5)
# Halle
for n,g,y in(("lewy",C.LEFT_HALL,80),("prawy",C.RIGHT_HALL,58)):
    uklad(12,40,y-8,y+8,"",y,"#f7cfcf"); T(21,y,f"Hall A3144\n{n}",14,weight="bold"); pin(40,y+5,"1 VCC","r"); pin(40,y,"3 OUT","r"); pin(40,y-5,"2 GND","r"); w(V5,(40,y+5),(47,y+5)); flaga(47,y+5,"+5 V",V5,1.5); w(GND,(40,y-5),(47,y-5)); masa(47,y-5,2)
    w(SYG,(40,y),(90,y)); dot(66,y,SYG); w(V3,(66,y),(66,y+10)); opor(66,y+5,"10 kΩ",True,5.5); flaga(66,y+9,"+3,3 V",V3,1); pin(90,y,gp(g),"l")
# HC-SR04
uklad(12,40,12,45,"",30,"#cfe0f5"); T(21,29,"HC-SR04\nczujnik\nodległości",14,weight="bold"); [pin(40,y,t,"r") for y,t in((41,"VCC"),(34,"Trig"),(26,"Echo"),(16,"GND"))]; w(V5,(40,41),(47,41)); flaga(47,41,"+5 V",V5,1.5); w(GND,(40,16),(47,16)); masa(47,16,2)
w(SYG,(40,34),(90,34)); pin(90,34,gp(C.SONAR_TRIG),"l"); w(SYG,(40,26),(90,26)); opor(57,26,"1 kΩ"); dot(70,26,SYG); w(SYG,(70,26),(70,13)); opor(70,19,"2 kΩ",True); masa(70,13,2); pin(90,26,gp(C.SONAR_ECHO),"l")
# sterownik i silniki
uklad(143,171,44,106,"sterownik\nAdafruit 3297\n(DRV8833)",64,"#ecd2f0"); T(157,104.2,"VMotor +",12.5); T(157,45.6,"VMotor −",12.5); masa(157,44)
for g,y in((C.LEFT_IN1,96),(C.LEFT_IN2,90),(C.RIGHT_IN1,80),(C.RIGHT_IN2,74),(C.DRIVER_ENABLE,54)): pin(120,y,gp(g),"r"); pin(143,y,PINY[g],"l"); w(SYG,(120,y),(143,y))
T(131.5,97.5,"PWM",11,c=SYG); T(131.5,81.5,"PWM",11,c=SYG); T(131.5,55.5,"włączanie",11,c=SYG); T(172,51,"VM, GND (rząd wejść),\nFLT, AS, BS:\nniepodłączone",11.5,"left",c="#555")
for n,y,p in(("lewy\n(z tyłu)",93,"B"),("prawy\n(z przodu)",77,"A")):
    for i in(3,-3): pin(171,y+i,f"{p}OUT{1 if i>0 else 2}","r"); w(MOT,(171,y+i),(194,y+i),lw=3); dot(181,y+i,MOT)
    a.add_patch(Circle((196,y),5,fc="#fff0a0",ec="k",lw=2,zorder=6)); T(196,y,"M",19,weight="bold"); T(202,y,"silnik\n"+n,13,"left"); a.plot([181]*2,[y-3,y-.6],color="k",lw=2,zorder=4); a.plot([181]*2,[y+.6,y+3],color="k",lw=2,zorder=4); [a.plot([179.2,182.8],[y+q]*2,color="k",lw=3,zorder=4) for q in(.6,-.6)]; T(183.6,y,"100 nF",11.5,"left")
# dlugosci przewodow
d=lambda x,y,od,do,c="#444":T(x,y,f"{DL[od,do]} mm",11.5,c=c,style="italic")
d(53,81.3,"Pico GP10","Hall lewy OUT"); d(53,59.3,"Pico GP11","Hall prawy OUT"); d(80,35.3,"Pico GP14","HC-SR04 Trig"); d(80,27.3,"Pico GP15","HC-SR04 Echo (dzielnik przy Pico)")
for y,g in((94.6,C.LEFT_IN1),(88.6,C.LEFT_IN2),(78.6,C.RIGHT_IN1),(72.6,C.RIGHT_IN2),(52.6,C.DRIVER_ENABLE)): d(131.5,y,f"Pico GP{g}","sterownik "+PINY[g])
d(176,97.4,"sterownik BOUT1, BOUT2","silnik lewy (z tyłu)"); d(176,81.4,"sterownik AOUT1, AOUT2","silnik prawy (z przodu)"); d(12.2,136,"ogniwo 1 (+), przedni koszyk","bezpiecznik"); d(31,131.6,"bezpiecznik","wyłącznik"); d(108,131.8,"wyłącznik","sterownik VMotor +"); d(65,129,"wyłącznik","przetwornica VIN"); d(18.5,114,"ogniwo 1 (−)","ogniwo 2 (+), tylny koszyk"); d(86.5,98.4,"przetwornica VOUT","Pico VSYS (39), z diodą po drodze")
# legenda i uwagi
for i,(c,t) in enumerate(((BAT,"plus ogniw, 6–8,4 V"),(V5,"5 V"),(V3,"3,3 V z Pico"),(SYG,"sygnały"),(MOT,"silniki"),(GND,"masa (wszystkie symbole masy są połączone)"))): y=36-3.2*i; w(c,(134,y),(141,y),lw=3.5); T(143,y,t,13,"left")
T(134,14.5,"• Masę sterownika i masę przetwornicy poprowadzić osobno do minusa ogniw.\n• Wyjścia Halli podciągać tylko do 3,3 V, nigdy do 5 V.\n• Echo daje 5 V: do Pico tylko przez dzielnik 1 kΩ / 2 kΩ.\n• Kondensatory 100 nF są zalecane, lutowane na zaciskach silników.\n• Długości z małym zapasem; pozostałe (masa, 5 V czujników) w podłączenia.md.\n• Kropka = połączenie, przecięcie bez kropki = brak połączenia.",12.5,"left","top",linespacing=1.5)
a.set_xlim(2,216); a.set_ylim(0,146); a.set_aspect("equal"); a.axis("off"); a.set_title("ANT, schemat ideowy połączeń",fontsize=24); plt.savefig(H/"schemat_polaczen.png",dpi=80,bbox_inches="tight",facecolor="w"); print("WYNIK schemat_polaczen.png, piny zgodne z programem i tabela:",len(PINY))
