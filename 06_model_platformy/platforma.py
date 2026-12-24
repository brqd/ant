"""Czesci platformy (FreeCAD). Strona bazowa: lewa (y>0, silnik z tylu, kolo posrednie x=-72); prawa = obrot o 180 st. wokol z."""
import sys, math, pathlib; sys.dont_write_bytecode=True
A=pathlib.Path(r"T:\3DPrint\ant"); sys.path[:0]=[str(A/"04_model_nogi"),str(A/"01_szkic_nogi")]
import czesci as C, Part
from FreeCAD import Vector as V, Placement as Pl, Rotation as Ro
P=C.P; B,G,M,N,HA,F,T=[P[k] for k in("body","gear","motor","sonar","hall","platform","fit")]; box,xcyl=C.box,C.xcyl
Yv=V(0,1,0); Z=V(0,0,1); hz=P["hip_z"]; hy=P["hip_y"]; HL=B["half_len"]; yi,yo=B["wall_y"],B["wall_y"]+B["wall_t"]; g0,g1=22.5,27.5; m=G["m"]
hips=(-108,-36,36,108); idl=(-72,0,72); MA=math.radians(F["motor_angle"]); mx=-72+m*18*math.sin(MA); mz=hz-m*18*math.cos(MA)     # zebnik pod kolem posrednim, odchylony od pionu do srodka robota
ycyl=lambda d,y0,y1,x=0,z=0:Part.makeCylinder(d/2,y1-y0,V(x,y0,z),Yv)
zcyl=lambda d,z0,z1,x=0,y=0:Part.makeCylinder(d/2,z1-z0,V(x,y,z0))
def rbox(x0,x1,y0,y1,z0,z1,r=3):
    b=box(x0,x1,y0,y1,z0,z1); return b.makeFillet(r,[e for e in b.Edges if abs(e.Length-(y1-y0))<1e-6 and abs(e.tangentAt(e.FirstParameter).y)>.9])
def fuse(a,*b): return a.fuse(list(b)).removeSplitter() if b else a
def gear(z,y0=g0,y1=g1):
    """ewolwenta, zab na kierunku +x; plaszczyzna xz"""
    a=math.radians(F["pa_deg"]); R=m*z/2; Rb=R*math.cos(a); Ra=R+m; Rf=R-1.25*m; inv=lambda q:math.tan(q)-q; h=(math.pi*m/2-F["tooth_thin"])/2/R+inv(a); pts=[]
    rs=[max(Rb,Rf)+(Ra-max(Rb,Rf))*i/10 for i in range(11)]; fl=[(r,h-inv(math.acos(min(1,Rb/r)))) for r in rs]; fl=([(Rf,fl[0][1])] if Rf<Rb else [])+fl
    for k in range(z):
        c=2*math.pi*k/z
        for r,w in fl: pts.append((r,c-w))
        for r,w in reversed(fl): pts.append((r,c+w))
    v=[V(r*math.cos(t),y0,r*math.sin(t)) for r,t in pts]; return Part.Face(Part.makePolygon(v+[v[0]])).extrude(V(0,y1-y0,0))
def _otwor_osi():
    """otwor z luzem i plytkie wglebienie na kryze"""
    d,h=F["axle_recess"]; return [ycyl(F["axle_d"]+T["loose"],20,30),ycyl(d,g1-h,30)]
def okna(ramiona):
    """otwory miedzy ramionami; narozniki zaokraglone"""
    s=F["spokes"]; r=ycyl(2*s["rim_r"],g0-1,g1+1).cut(ycyl(2*s["hub_r"],g0-2,g1+2))
    for a,w in ramiona: b=box(0,s["rim_r"]+1,g0-2,g1+2,-w/2,w/2); b.rotate(V(0,0,0),Yv,-a); r=r.cut(b)
    o=[]
    for k in r.Solids:      # obrys odsuniety do srodka i z powrotem = zaokraglone narozniki
        f=next(q for q in k.Faces if q.normalAt(0,0).y<-.99); f=f.makeOffset2D(-s["fillet"],0).makeOffset2D(s["fillet"],0); o.append(f.extrude(V(0,g1-g0+2,0)))
    return o
def dysk():
    d=gear(G["z_disc"]).cut(_otwor_osi()+okna(F["spokes"]["disc"])); th=P["hole"]["throat_d"]/2; t2=P["disc_t"]/2
    for rr,a in zip(P["crank_holes"],(0,120,240)):
        x,z=rr*math.cos(math.radians(a)),rr*math.sin(math.radians(a)); c=th+t2*math.tan(math.atan(rr/P["rod_len"])+math.radians(P["hole"]["cone_extra_deg"]))
        d=d.cut(Part.makeCone(c,th,t2,V(x,g0,z),Yv)).cut(Part.makeCone(th,c,t2,V(x,g0+t2,z),Yv))
    return d
def kolo():
    d=gear(G["z_idler"]).cut(_otwor_osi()+okna(F["spokes"]["idler"]))
    for a in F["magnet_deg"]: a=math.radians(a); d=d.cut(ycyl(F["magnet_d"],g0-1,g0+F["magnet_h"],G["sensor_r"]*math.cos(a),G["sensor_r"]*math.sin(a)))
    k=F["mark"]; a=math.radians(k["deg"]); return d.cut(ycyl(k["d"],g1-k["h"],g1+1,k["r"]*math.cos(a),k["r"]*math.sin(a)))      # znak: wskazuje te sama strone (gora/dol) co otwor w przednim dysku
def zebnik():
    e=F["shaft_play"]; tip=yi+M["shaft_out"]; d=fuse(gear(G["z_pinion"]),ycyl(G["sleeve_d"],G["sleeve_y"],g0+.5)); f0=tip-M["shaft_flat_len"]+.2; w=(M["shaft_flat"]+e)/2; hole=ycyl(M["shaft_d"]+e,G["sleeve_y"]-1,tip+.2)
    hole=hole.cut([box(-9,9,f0,tip+1,w,9),box(-9,9,f0,tip+1,-9,-w)])       # przekroj D zaczyna sie dopiero za okragla czescia osi
    s=G["pinion_screw_head"]; return d.cut(hole).cut(ycyl(G["pinion_screw_d"]+.3,tip-1,30)).cut(ycyl(s[0]+.3,g1-s[1],30))
def os_kola():
    """wspolna os dyskow i kol posrednich: kryza od zewnatrz, trzon wciskany w scianke"""
    return C._pin(F["axle_d"],F["axle_flange_y"]-F["axle_tip_y"],F["axle_flange_d"],F["axle_flange_t"],T["pin_flat"])
PINS=[tuple(p) for k in("deck_pins","tray_pins","spacer_pins") for p in F[k]]
def _podl(d,y0,y1,odl,z):
    """otwor podluzny; odl = odleglosci od osi silnika"""
    a,b=[mx-q for q in odl]; return [ycyl(d,y0,y1,a,z),ycyl(d,y0,y1,b,z),box(b,a,y0,y1,z-d/2,z+d/2)]
def _pas(a,b,t):
    """poprzeczka kratownicy o szerokosci t, przez cala grubosc scianki"""
    L=math.hypot(b[0]-a[0],b[1]-a[1]); k=box(-10,L+10,yi-2,yo+2,-t/2,t/2); k.rotate(V(0,0,0),Yv,-math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))); k.translate(V(a[0],0,a[1])); return k
def kratownica():
    """trojkatne otwory scianki; laczniki i osie otoczone materialem grubosci t. Pole przy silniku (x<0, dol) lite"""
    K=F["truss"]; t=K["t"]; m,(a,b),(l0,l1),(h0,h1)=K["mid"],K["side"],K["low"],K["high"]; r=K["fillet"]; fx,fz=F["front_pin"]
    ob=[ycyl(P["yaw_pin_d"]+2*t,yi-2,yo+2,*p) for p in(*PINS,(fx,fz),(-fx,fz))]+[ycyl(F["axle_d"]+2*t,yi-2,yo+2,h,hz) for h in(*hips,*idl)]; o=[]
    pola=[(-m,m,l0,l1,[((0,l1),(s*m,l0)) for s in(-1,1)]),(-m,m,h0,h1,[((0,h0),(s*m,h1)) for s in(-1,1)]),(a,b,l0,l1,[((a,l1),(b,l0))]),(a,b,h0,h1,[((a,h0),(b,h1))]),(-b,-a,h0,h1,[((-a,h0),(-b,h1))])]
    for x0,x1,z0,z1,pp in pola:
        for k in box(x0,x1,yi-1,yo+1,z0,z1).cut([_pas(*p,t) for p in pp]+ob).Solids:
            f=next(q for q in k.Faces if q.normalAt(0,0).y<-.99)
            if f.Area>12: o.append(f.makeOffset2D(-r,0).makeOffset2D(r,0).extrude(V(0,yo-yi+2,0)))
    return o
def scianka():
    """lewa; otwory na laczniki sa symetryczne, zeby prawa byla ta sama czescia (obrot o 180 st.)"""
    a=[ycyl(F["boss_d"],yi+1,F["boss_y"],h,hz) for h in(*hips,*idl)]; hx=G["sensor_r"]; pw,ph=HA["pocket_w"],HA["pocket_h"]; zt=hz+HA["h"]/2+.1; q=HA["wall"]
    a+=[box(h-B["br_w"]/2,h+B["br_w"]/2,yo-1,hy+8,*z) for h in hips for z in(B["br_bot"],B["br_top"])]; a.append(box(hx-pw/2-q,hx+pw/2+q,yo-1,HA["front_y"],zt-ph-q,zt+q))
    w=fuse(box(-HL,HL,yi,yo,B["z_bot"],B["br_top"][1]),*a); c=[]
    c+=[zcyl(P["yaw_pin_d"]+T["loose"],z[0]-1,z[1]+1,h,hy) for h in hips for z in(B["br_bot"],B["br_top"])]+[ycyl(F["axle_d"]+T["press"],F["axle_tip_y"],40,h,hz) for h in(*hips,*idl)]+[ycyl(F["axle_push_d"],0,40,h,hz) for h in(*hips,*idl)]   # slepy otwor: dno zatrzymuje os, przez Ø2 mozna ja wypchnac
    c+=[ycyl(P["yaw_pin_d"]+T["press"],0,yo+1,*p) for p in PINS]; fx,fz=F["front_pin"]; c+=[ycyl(P["yaw_pin_d"]+T["press"],0,yo+1,s*fx,fz) for s in(-1,1)]
    X=lambda d:mx+M["shaft_from_end"]-d      # d od konca przekladni; silnik skierowany w -x
    c+=[ycyl(G["sleeve_hole_d"],0,yo+1,mx,mz),*_podl(M["peg_hole"],yi-1,yi+M["peg_h"]+.3,M["peg_slot"],mz)]+[q for s in(-1,1) for q in _podl(M["mount_hole"],0,yo+1,M["mount_slot"],mz+s*M["mount_mid"]/2)]
    c.append(box(X(M["len"]+1),X(M["clip_from_end"]-1),yi-1,yi+M["clip_recess"],mz-12,mz+12)); c.append(box(hx-pw/2,hx+pw/2,yi-1,HA["front_y"]-HA["skin"],zt-ph,zt))
    return w.cut(c+kratownica()).removeSplitter()
def _blok(x,z,z0,z1): return box(x-F["block"]/2,x+F["block"]/2,-yi,yi,z0,z1)
def _gniazda(s,pp):
    """gniazda zatrzaskow od obu scianek; 0,2 zapasu przy dnie, zeby leb dochodzil do scianki"""
    c=[]
    for x,z in pp:
        for q in(1,-1): g=C.gniazdo(B["wall_t"]-1,C.YAW_LEN+.2); g.Placement=Pl(V(x,q*yo,z),Ro(Z,-90*q)); c.append(g)
    return s.cut(c)
def _ster():
    """srodki dwoch otworow sterownika (Adafruit 3297)"""
    e=P["driver"]; return [(e["x0"]+e["len"]/2+s*e["hole_dx"]/2,e["hole_y"]) for s in(-1,1)]
def _gniazdo_przetw(z0,z1):
    """gniazdo na klej: plytka lezy na polkach rowno z pokladem, pod polami lutowniczymi otwor na wylot"""
    e=P["buck"]; g=e["gap"]; a,b,w=e["x0"]-g,e["x0"]+e["len"]+g,e["w"]/2+g; zp=z1-e["pcb_t"]; l,k=e["ledge"],e["glue"]; m=(a+b)/2
    return [box(a,b,-w,w,zp,z1+1),box(a,a+e["open"],-w,w,z0-1,z1+1),box(a,b-l,-w+l,w-l,z0-1,z1+1),box(m-k[0]/2,m+k[0]/2,-w-k[1],w+k[1],zp,z1+1)]
def wylacznik():
    """przycisk wg rysunku, os wzdluz robota, ramka od przodu, nakretka od srodka"""
    e=P["switch"]; x,z=e["panel_x"],e["z"]; c=lambda d,a,b:xcyl(d,a,b,0,z); q=lambda w,a,b:box(a,b,-w/2,w/2,z-w/2,z+w/2); x1=x-e["thread_len"]; x2=x1-e["body_len"]
    return fuse(c(e["thread_d"],x1,x+.1),c(e["body_d"],x2,x1+.1),q(e["bezel"],x,x+e["bezel_t"]),q(e["button"],x+e["bezel_t"]-.1,x+e["bezel_t"]+e["button_t"]),c(e["nut_af"]/math.cos(math.pi/6),x-e["panel_t"]-e["nut_t"],x-e["panel_t"]),*[box(x2-e["tab_len"],x2+.1,-2.45,2.45,z+s*e["tab_dx"]/2-.4,z+s*e["tab_dx"]/2+.4) for s in(-1,1)])
def _wzdluz(p,x0,x1):
    """wielokat (y,z) wyciagniety wzdluz x"""
    v=[V(x0,*q) for q in p]; return Part.Face(Part.makePolygon(v+[v[0]])).extrude(V(x1-x0,0,0))
def _wlot(q,z0,z1):
    """waskie rozciecie od otworu do brzegu plyty, przy jednym boku otworu: tasme wsuwa sie z boku, juz przylutowana"""
    x0,_,y0,y1=q; return box(x0,x0+F["cable_slit"],*((y1-.5,yi+1) if y1>0 else (-yi-1,y0+.5)),z0,z1)
def przegrodka(x,pol=False):
    """poprzeczna przegrodka z dwiema podluznymi szczelinami na przewody, otwartymi od gory waskim rozcieciem w srodku; konce szczelin od strony +y skosne, zeby drukowaly sie bez podpor"""
    e=F["cable_rib"]; z=B["deck_z"]+B["deck_t"]; h=e["rear_h"] if x==e["x"][0] else e["slot_h"]; k=min(h,2.5); a,b=e["y"]; x0,x1=x-e["t"]/2,x+e["t"]/2
    return box(x0,x1,-yi,a if pol else yi,z-.5,z+h+e["top"]).cut([_wzdluz([(u,z),(v,z),(v,z+h-k),(v-k,z+h),(u,z+h)],x0-1,x1+1) for u,v in((a,b),(-b,-a))]+[box(x0-1,x1+1,s*(a+b)/2-F["cable_slit"]/2,s*(a+b)/2+F["cable_slit"]/2,z+h-1,z+h+9) for s in(-1,1)])
def poklad():
    z0,z1=B["deck_z"],B["deck_z"]+B["deck_t"]; K=P["pico"]; pk=[(K["x0"]+a,s*K["hole_dy"]/2) for a in(2,49) for s in(-1,1)]
    W=P["switch"]; xp=W["panel_x"]; s=fuse(box(-HL,xp,-yi,yi,z0,z1),box(xp-W["panel_t"],xp,-yi,yi,W["panel_z0"],z1),*[_blok(x,z,z-6,z0+.5) for x,z in F["deck_pins"]],*[zcyl(4.5,z1-.5,z1+F["pico_post_h"],*p) for p in pk],*[zcyl(4.5,z1-.5,z1+P["driver"]["post_h"],*p) for p in _ster()],*[box(a,a+1.9,-7.5,-4.5,z1-.5,z1+P["driver"]["post_h"]) for a in(P["driver"]["x0"]+.3,P["driver"]["x0"]+P["driver"]["len"]-2.2)],*[przegrodka(x) for x in F["cable_rib"]["x"]],*[przegrodka(x,True) for x in F["cable_rib"]["half"]])   # podparcia miedzy polami lutowniczymi
    sl=_gniazdo_przetw(z0,z1)+[xcyl(W["hole_d"],xp-9,xp+9,0,W["z"]),box(W["cable_cut"][0],xp+1,-W["cable_cut"][1],W["cable_cut"][1],W["cable_cut"][2],z1+1)]+[box(*q,z0-1,z1+1) for q in F["cable_hole"].values() if isinstance(q,list)]+[zcyl(P["fuse"]["deck_hole_d"],B["tray_z"]+B["tray_t"]-P["fuse"]["depth"]-3,z1+1,P["fuse"]["x"],0),box(*P["fuse"]["deck_wire"],z0-1,z1+1)]+[_wlot(q,z0-1,z1+1) for q in[*F["cable_hole"].values(),P["fuse"]["deck_wire"]] if isinstance(q,list)]      # oprawka bezpiecznika i przewody obok niej
    return _gniazda(s,F["deck_pins"]).cut(sl+[zcyl(N["screw_pilot"],z1-2,z1+9,*p) for p in pk+_ster()])
def _skos(a,b,w,z0,z1):
    """rozciecie szerokosci w z punktu a do b (x,y)"""
    d=V(b[0]-a[0],b[1]-a[1],0); r=box(0,d.Length,-w/2,w/2,z0,z1); r.Placement=Pl(V(*a,0),Ro(Z,math.degrees(math.atan2(d.y,d.x)))); return r
def taca():
    z0,z1=B["tray_z"],B["tray_z"]+B["tray_t"]; k,h=F["tray_block_cut"]; s=fuse(box(-HL,HL,-yi,yi,z0,z1),*[_blok(x,z,z-6,z0+.5) if z<z0 else _blok(x,z,z1-.5,z+6) for x,z in F["tray_pins"]])
    return _gniazda(s,F["tray_pins"]).cut([box(x-2,x+2,*y,z0-1,z1+1) for x in F["strap_x"] for y in((11,12.8),(-12.8,-11))]+[zcyl(d,z0-1,z1+1,x,y) for x,y,d in F["tray_wire"]["holes"]]+[box(x-F["cable_slit"]/2,x+F["cable_slit"]/2,y,yi+1,z0-1,z1+1) for x,y,_ in F["tray_wire"]["holes"]]+[_skos((P["fuse"]["x"],0),F["tray_wire"]["holes"][2][:2],F["cable_slit"],z0-1,z1+1)]+[zcyl(P["fuse"]["hole_d"],z0-1,z1+1,P["fuse"]["x"],0)]+[_wzdluz([(-k,z-7),(k+1,z-7),(k+1,z-6),(k-h,z-6+h),(-k,z-6+h)],x-7,x+7) for x,z in F["tray_pins"] if z<z0])      # podciecie: miejsce na przewody nad pokladem
def rozporka():
    (x,z),_=F["spacer_pins"]; return _gniazda(_blok(0,z,z-6,z+6),[(0,z)])
def przod():
    fx,fz=F["front_pin"]; zb=B["tray_z"]+B["tray_t"]+.2; s0=HL+N["plate_t"]; zc=N["z0"]+N["h"]/2; pk=[(i*N["hole_dx"]/2,zc+j*N["hole_dz"]/2) for i in(-1,1) for j in(-1,1)]
    s=fuse(box(HL,s0,-N["w_max"]/2,N["w_max"]/2,zb,N["z0"]+N["h"]+.5),box(fx-6,HL+.5,-yi,yi,zb,fz+6),*[xcyl(4,s0-.5,s0+N["standoff"],y,z) for y,z in pk])
    return _gniazda(s,[(fx,fz)]).cut([xcyl(N["screw_pilot"],HL-4,s0+9,y,z) for y,z in pk])
# atrapy
def silnik():
    X=lambda d:mx+M["shaft_from_end"]-d; g=M["gearbox_len"]; s=fuse(box(X(g),X(0),yi-M["t"],yi,mz-M["w"]/2,mz+M["w"]/2),box(X(M["len"]),X(g)+.5,yi-M["t"]+1,yi-1,mz-9.75,mz+9.75),ycyl(M["peg_d"],yi-.5,yi+M["peg_h"],X(M["peg_from_end"]),mz),box(X(M["len"]),X(M["clip_from_end"]),yi-1.5,yi+M["clip_bulge"],mz-10,mz+10))
    tip=yi+M["shaft_out"]; f=tip-M["shaft_flat_len"]; w=M["shaft_flat"]/2; k=[box(mx-9,mx+9,f,tip+1,mz+w,mz+9),box(mx-9,mx+9,f,tip+1,mz-9,mz-w)]
    for q in k: q.rotate(V(mx,0,mz),Yv,-(165+3*(F["motor_angle"]-90)+525))      # os obraca sie z zebnikiem: sciecia jak w zlozeniu dla phi = 90 st.
    sh=ycyl(M["shaft_d"],yi-.5,tip,mx,mz).cut(k)
    return fuse(s,sh).cut([ycyl(3.2,-9,yi+1,X(M["mount_from_end"]),mz+q*M["mount_spacing"]/2) for q in(-1,1)])
def sruby_m3():
    x=mx+M["shaft_from_end"]-M["mount_from_end"]; r=[]
    for q in(-1,1): z=mz+q*M["mount_spacing"]/2; r.append(fuse(ycyl(3,yo-25,yo,x,z),ycyl(5.5,yo,yo+3,x,z))); r.append(ycyl(6,yi-M["t"]-2.4,yi-M["t"],x,z).cut(ycyl(3,-20,20,x,z)))
    return Part.makeCompound(r)
def pico():
    K=P["pico"]; z=B["deck_z"]+B["deck_t"]+F["pico_post_h"]; s=fuse(box(K["x0"],K["x0"]+K["len"],-K["w"]/2,K["w"]/2,z,z+1),box(K["x0"]-K["usb_out"],K["x0"]+6,-4,4,z+1,z+3.6),box(K["x0"]+22,K["x0"]+30,-4,4,z+1,z+2.2),box(K["x0"]+36,K["x0"]+46,-5,5,z+1,z+3)); return s.cut([zcyl(2.1,z-1,z+2,K["x0"]+a,q*K["hole_dy"]/2) for a in(2,49) for q in(-1,1)])
def sterownik():
    e=P["driver"]; z=B["deck_z"]+B["deck_t"]+e["post_h"]; t=z+e["pcb_t"]; b=box(e["x0"],e["x0"]+e["len"],-e["w"]/2,e["w"]/2,z,t).cut([zcyl(2.2,z-1,t+1,*p) for p in _ster()])
    return fuse(b,box(e["x0"]+6,e["x0"]+19,-4,3,t-.1,t+2))
def przetwornica(): e=P["buck"]; t=B["deck_z"]+B["deck_t"]; z=t-e["pcb_t"]; x=e["x0"]; return fuse(box(x,x+e["len"],-e["w"]/2,e["w"]/2,z,t),box(x+4,x+e["len"]-1,-5.5,5.5,t-.1,z+e["h"]))
def oprawka():
    """oprawka bezpiecznika: korek nad taca, nakretka pod nia, korpus przez poklad"""
    e=P["fuse"]; z=B["tray_z"]+B["tray_t"]; x=e["x"]; zn=B["tray_z"]
    return fuse(zcyl(e["cap_d"],z,z+e["cap_h"],x),zcyl(e["body_d"],z-e["depth"],z+.1,x),zcyl(e["nut_d"],zn-e["nut_t"],zn,x))
def koszyk(x):
    l,w,h=F["holder"]; z=B["tray_z"]+B["tray_t"]; return box(x-l/2,x+l/2,-w/2,w/2,z,z+h).cut(xcyl(19,x-33.5,x+33.5,0,z+10.5)).cut(box(x-33.5,x+33.5,-9.5,9.5,z+10.5,z+30))
def ogniwo(x): return xcyl(P["cell"]["d"],x-P["cell"]["len"]/2,x+P["cell"]["len"]/2,0,B["tray_z"]+B["tray_t"]+10.5)
def sonar():
    s0=HL+N["plate_t"]+N["standoff"]; z=N["z0"]; r=fuse(box(s0,s0+N["pcb_t"],-N["w"]/2,N["w"]/2,z,z+N["h"]),*[xcyl(N["eye_d"],s0+.5,s0+N["depth"],i*N["eye_dx"]/2,z+10) for i in(-1,1)],box(s0+.5,s0+3,-5.1,5.1,z-14,z+2)); return r.cut([xcyl(2,s0-1,s0+2,i*N["hole_dx"]/2,z+10+j*N["hole_dz"]/2) for i in(-1,1) for j in(-1,1)])
def hall():
    y1=HA["front_y"]-HA["skin"]; x=G["sensor_r"]; s=box(x-HA["w"]/2,x+HA["w"]/2,y1-HA["t"],y1,hz-HA["h"]/2,hz+HA["h"]/2)
    return fuse(s,*[box(x+i*1.27-.25,x+i*1.27+.25,y1-HA["t"]/2-.2,y1-HA["t"]/2+.2,hz-HA["h"]/2-1,hz-HA["h"]/2+.3) for i in(-1,0,1)],*[box(x+i*1.27-.25,x+i*1.27+.25,8,y1-HA["t"]/2+.2,hz-HA["h"]/2-1,hz-HA["h"]/2-.6) for i in(-1,0,1)])
X_=V(1,0,0)
# nazwa: (funkcja, sztuk na robota, obrot do druku)
DRUK={"scianka":(scianka,2,(X_,90)),"poklad":(poklad,1,(X_,90)),"taca":(taca,1,(X_,90)),"przod_czujnika":(przod,1,(X_,0)),"rozporka":(rozporka,2,(X_,90)),"dysk":(dysk,8,(X_,-90)),"kolo_posrednie":(kolo,6,(X_,-90)),"zebnik":(zebnik,2,(X_,-90)),"os_kola":(os_kola,14,(X_,0)),"sworzen_pionowy":(C.yaw_pin,22+16,(X_,0))}
def zloz(phi=math.pi/2,r=None):
    """lista: nazwa, klucz bryly, polozenie. phi: polozenie trzpienia dysku pierwszej (tylnej) pary po prawej; strony przesuniete o 180 st."""
    o=[]; HALF=Pl(V(0,0,0),Ro(Z,180))
    for sd,W in(("L",Pl()),("P",HALF)):
        def add(n,k,p=Pl()): o.append((f"{n}_{sd}",k,W.multiply(p)))
        add("scianka","scianka"); add("silnik","silnik"); add("sruby_m3","sruby_m3"); add("hall","hall")
        # obrot kol: kat dysku w ukladzie strony
        ph=lambda h:(phi+(math.pi if sd=="L" else 0)+(0 if hips.index(h)%2==0 else math.pi)); loc=lambda h:ph(h) if sd=="L" else math.pi-ph(-h)
        hole=math.radians(dict(zip(P["crank_holes"],(0,120,240)))[r or P["crank_r"]])     # trzpien w otworze r: dysk obrocony o 0, 8 albo 16 zebow
        rot=lambda a,x,z:Pl(V(x,0,z),Ro(Yv,-math.degrees(a)))
        for h in hips: add(f"dysk{h}","dysk",rot(loc(h)-hole,h,hz)); add(f"os_d{h}","os_kola",Pl(V(h,F["axle_flange_y"],hz),Ro(Z,-90)))
        psi=math.radians(7.5)-loc(hips[0])
        pk=psi+(-1 if sd=="L" else 1)*math.pi/2      # znak u gory, gdy otwor w przednim dysku tej strony jest u gory (przestawienie o 6 zebow)
        for h in idl: add(f"kolo{h}","kolo_posrednie",rot(pk,h,hz)); add(f"os_k{h}","os_kola",Pl(V(h,F["axle_flange_y"],hz),Ro(Z,-90)))
        add("zebnik","zebnik",rot(math.radians(165)+3*(MA-math.pi/2)-2*psi,mx,mz)); fx,fz=F["front_pin"]
        for i,(x,z) in enumerate(PINS+[(fx if sd=="L" else -fx,fz)]): add(f"lacznik{i}","sworzen_pionowy",Pl(V(x,yo,z),Ro(Z,-90)))
    for n in("poklad","taca","przod_czujnika","pico","sterownik","przetwornica","koszyk1","koszyk2","ogniwo1","ogniwo2","hc_sr04","wylacznik","oprawka"): o.append((n,n,Pl()))
    for i,(x,z) in enumerate(F["spacer_pins"]): o.append((f"rozporka{i}","rozporka",Pl(V(x,0,0),Ro())))
    return o
def bryly():
    """bryly do zlozen; lacznik w ksztalcie wcisnietym, do druku sluzy funkcja z DRUK (ramiona rozchylone)"""
    S={k:f() for k,(f,_,_) in DRUK.items()}; S["sworzen_pionowy"]=C.yaw_pin(True); S={k:(s if s.ShapeType=="Solid" else s.Solids[0]) if len(s.Solids)==1 else s for k,s in S.items()}
    a,b=F["holder_x"]; S.update(silnik=silnik(),sruby_m3=sruby_m3(),hall=hall(),pico=pico(),sterownik=sterownik(),przetwornica=przetwornica(),koszyk1=koszyk(a),koszyk2=koszyk(b),ogniwo1=ogniwo(a),ogniwo2=ogniwo(b),hc_sr04=sonar(),wylacznik=wylacznik(),oprawka=oprawka()); return S
