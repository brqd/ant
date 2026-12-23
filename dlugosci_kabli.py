"""Dlugosci przewodow z polozen czesci (params.json): droga po katach prostych przez otwory w pokladzie i tacy + zapas. Wpisuje tabele do podłączenia.md."""
import json, math, pathlib, re, sys; sys.dont_write_bytecode=True; H=pathlib.Path(__file__).resolve().parent
P=json.loads((H/"params.json").read_text(encoding="utf-8")); F,B,W,S,G=[P[k] for k in("platform","body","switch","sonar","gear")]; ZAPAS=30      # mm na przewod: odizolowanie, lutowanie i luz
zg=B["deck_z"]+B["deck_t"]+4; zd=B["deck_z"]-4; zt=B["tray_z"]+B["tray_t"]; x0=P["pico"]["x0"]; za,zp=F["holder_x"]; l=F["holder"][0]/2
def nozka(n):      # USB do tylu, elementy do gory: nozki 1-20 po prawej stronie robota (y<0)
    i=n-1 if n<=20 else 40-n; return (x0+1.4+2.54*i,-8.9 if n<=20 else 8.9,zg)
OT,OP=[[(x,0,zg),(x,0,zd)] for x in(-36,38)]; PR=[(W["cable_cut"][0]+3,0,zg),(W["cable_cut"][0]+3,0,zd)]; TT,TP=[[(x,0,zt+3),(x,0,zg)] for x in(-81.5,81.5)]      # otwory pokladu: tylny, przedni, wycicie z przodu; szczeliny tacy
od=lambda q:q[::-1]
e=P["driver"]; ster=lambda s:(e["x0"]+(e["len"] if s>0 else 0),8.9,zg); b=P["buck"]; pz=(b["x0"],6,zg-4)
wyl=(W["panel_x"]-W["thread_len"]-W["body_len"]-W["tab_len"],0,W["z"]); bez=(76,0,zg); bez2=(47,0,zg); son=(P["body"]["half_len"]+S["plate_t"]+S["standoff"],5,S["z0"]-S["plug"][1])
mot=lambda s:(s*(57.3-P["motor"]["shaft_from_end"]+P["motor"]["len"]),-s*(B["wall_y"]-P["motor"]["t"]/2),47); hal=lambda s:(s*G["sensor_r"],s*8,68)      # s=+1: silnik prawy (przod) / Hall lewy
t3,t4=(za+l,0,zt+10),(zp-l,0,zt+10); minus,plus=(za-l,0,zt+10),(zp+l,0,zt+10)
K=[("zasilanie, 0,5 mm²",[("ogniwo 1 (+), przedni koszyk","bezpiecznik",[plus,*TP,bez]),("bezpiecznik","wyłącznik",[bez2,*PR,wyl]),("ogniwo 1 (−)","ogniwo 2 (+), tylny koszyk",[t4,t3]),
 ("wyłącznik","sterownik VM",[wyl,*od(PR),ster(1)]),("wyłącznik","przetwornica VIN",[wyl,*od(PR),pz]),("ogniwo 2 (−)","sterownik GND",[minus,*TT,ster(1)]),("ogniwo 2 (−)","przetwornica GND",[minus,*TT,pz])]),
("silniki, 0,25 mm² (po 2 przewody, skręcone)",[("sterownik AOUT1, AOUT2","silnik lewy (z tyłu)",[ster(-1),*OT,mot(-1)],2),("sterownik BOUT1, BOUT2","silnik prawy (z przodu)",[ster(1),*OP,mot(1)],2)]),
("5 V, 3,3 V i masa czujników, 0,14–0,25 mm²",[("przetwornica VOUT","Pico VSYS (39), z diodą po drodze",[pz,nozka(39)]),("przetwornica GND","Pico GND (38)",[pz,nozka(38)]),("przetwornica VOUT","HC-SR04 VCC",[pz,PR[0],son]),("Pico GND (18)","HC-SR04 GND",[nozka(18),PR[0],son]),
 ("przetwornica VOUT","Hall lewy VCC",[pz,*OT,hal(1)]),("przetwornica VOUT","Hall prawy VCC",[pz,*OT,hal(-1)]),("Pico GND (13)","Hall lewy GND",[nozka(13),*OT,hal(1)]),("Pico GND (13)","Hall prawy GND",[nozka(13),*OT,hal(-1)]),("Pico 3V3 OUT (36)","2 oporniki 10 kΩ przy GP10 i GP11",[nozka(36),nozka(14)])]),
("sygnały, 0,14 mm²",[("Pico GP2, GP3","sterownik AIN1, AIN2",[nozka(4),ster(1)],2),("Pico GP6, GP7","sterownik BIN1, BIN2",[nozka(9),ster(1)],2),("Pico GP9","sterownik SLP",[nozka(12),ster(1)]),("Pico GP10","Hall lewy OUT",[nozka(14),*OT,hal(1)]),("Pico GP11","Hall prawy OUT",[nozka(15),*OT,hal(-1)]),("Pico GP14","HC-SR04 Trig",[nozka(19),PR[0],son]),("Pico GP15","HC-SR04 Echo (dzielnik przy Pico)",[nozka(20),PR[0],son])])]
dl=lambda p:math.ceil((sum(abs(u-v) for a,c in zip(p,p[1:]) for u,v in zip(a,c))+ZAPAS)/10)*10
DL={q[:2]:dl(q[2]) for _,g in K for q in g}      # (od, do) -> mm, uzywa schemat_polaczen.py
o=["## Długości przewodów","",f"Policzone z modelu 3D przez `dlugosci_kabli.py`: droga po kątach prostych przez otwory w pokładzie i tacy, plus {ZAPAS} mm zapasu, w górę do 10 mm. Długość dotyczy jednego przewodu.",""]
for g,L in K:
    o+=[f"**{g}**","","| Od | Do | Sztuk | Długość [mm] |","|---|---|---|---|"]+[f"| {q[0]} | {q[1]} | {(q[3:] or (1,))[0]} | {dl(q[2])} |" for q in L]+["",f"Razem: {sum(dl(q[2])*(q[3:] or (1,))[0] for q in L)/1000:.1f} m.".replace(".",",",1),""]
o+=["- Przedni koszyk zakładać plusem do przodu, tylny minusem do tyłu; złącze obu ogniw jest pośrodku.","- Położenie bezpiecznika (na pokładzie, między przednim otworem a szczeliną tacy) i końcówek koszyków jest założone. Oprawka bezpiecznika i gotowe przewody koszyków zastępują część długości: skracać dopiero po przymierzeniu.","- Przewody silników i Halli odsunąć od kół zębatych i nóg, przypiąć opaską.","- Przewody na pokładzie przełożyć przez szczeliny przegródek (przy Pico i z przodu) **przed** przylutowaniem lub założeniem wtyczek: szczelina ma 2,5 mm wysokości. Górne otwory ścianek odsłaniają przewody od strony kół.",""]
def zapisz():
    f=H/"podłączenia.md"; t=f.read_bytes().decode("utf-8"); n="\r\n" if "\r\n" in t else "\n"; t=t.replace("\r\n","\n"); s="\n".join(o); t=re.sub(r"## Długości przewodów\n.*?(?=\n## )",lambda m:s,t,flags=re.S) if "## Długości przewodów\n" in t else t.replace("## Kolejność sprawdzania",s+"\n## Kolejność sprawdzania"); f.write_bytes(t.replace("\n",n).encode("utf-8")); print("WYNIK dlugosci przewodow wpisane")
if __name__=="__main__": zapisz()
