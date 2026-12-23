import sys, math, os, itertools; sys.dont_write_bytecode=True
sys.path[:0]=[r"T:\3DPrint\ant\04_model_nogi",r"T:\3DPrint\ant\01_szkic_nogi"]
import czesci as C, Part, FreeCAD as App
from kinematyka import foot
from FreeCAD import Vector as V
P,Q=C.P,C.Q; B,G,M,N=P["body"],P["gear"],P["motor"],P["sonar"]; box=C.box; hy,hz=45,70; HL=B["half_len"]; yi,yo=B["wall_y"],B["wall_y"]+B["wall_t"]; bz=B["tray_z"]+B["tray_t"]
ycyl=lambda d,y0,y1,x,z:Part.makeCylinder(d/2,y1-y0,V(x,y0,z),V(0,1,0)); zcyl=lambda d,z0,z1,x,y:Part.makeCylinder(d/2,z1-z0,V(x,y,z0))
S={k:f().Solids[0] for k,(f,_,_) in C.CZESCI.items()}; S["sworzen_pionowy"]=C.yaw_pin(True).Solids[0]; hips=[-108,-36,36,108]; idl=[-72,0,72]; sx=72; sz=43
def leg(h,phi,right,r=P["crank_r"]):
    *_,yaw,pit=foot(r,phi); y,z=C.L*math.cos(pit),C.L*math.sin(pit); out={}
    def put(n,sh,pos,tilt=False,ax=None):
        q=sh.copy()
        if ax: q.rotate(V(0,0,0),*ax)
        if tilt: q.rotate(V(0,0,0),V(1,0,0),math.degrees(pit))
        q.translate(V(*pos)); q.rotate(V(0,0,0),V(0,0,1),-math.degrees(yaw)); q.translate(V(h,hy,hz)); out[n]=q.mirror(V(0,0,0),V(0,1,0)) if right else q
    put("zwrotnica",S["zwrotnica"],(0,0,0)); put("belka_dolna",S["belka_dolna_z_trzpieniem"],(0,0,0),1); put("belka_gorna",S["belka_gorna"],(0,0,C.s),1); put("szpikulec",S["szpikulec"],(0,y,z))
    for i,p in enumerate(((0,0),(0,C.s),(y,z),(y,z+C.s))): put(f"sworzen{i}",S["sworzen_poziomy"],(-C.co,*p),1); put(f"zatyczka{i}",S["zatyczka"],(C.co,*p),0,(V(0,0,1),180))
    e=C.YAW_LEN-Q["yaw_pin_in"]; put("pion_g",S["sworzen_pionowy"],(0,0,C.K1+e),0,(V(0,1,0),90)); put("pion_d",S["sworzen_pionowy"],(0,0,C.K0-e),0,(V(0,1,0),-90)); return out
def disc(h,phi,right):
    d=ycyl(39,22.5,27.5,0,0).fuse(ycyl(7,4,22.5,0,0)); T=P["hole"]["throat_d"]/2
    for rr,a in zip(P["crank_holes"],(0,120,240)):
        t=phi+math.radians(a); x,z=rr*math.cos(t),rr*math.sin(t); c=T+2.5*math.tan(math.atan(rr/20)+math.radians(P["hole"]["cone_extra_deg"]))
        d=d.cut(Part.makeCone(c,T,2.5,V(x,22.5,z),V(0,1,0))).cut(Part.makeCone(T,c,2.5,V(x,25,z),V(0,1,0)))
    d.translate(V(h,0,hz)); return d.mirror(V(0,0,0),V(0,1,0)) if right else d
def static():
    o={}
    for n,sg in(("L",1),("P",-1)):
        w=box(-HL,HL,yi,yo,B["z_bot"],B["br_top"][1]); f=-sg     # silnik prawy z przodu (x>0), lewy z tylu
        for h in hips:
            for z0,z1 in(B["br_bot"],B["br_top"]): w=w.fuse(box(h-8,h+8,yo,hy+8,z0,z1)).cut(zcyl(6.4,z0-1,z1+1,h,hy))
            w=w.fuse(ycyl(11,6,yi,h,hz))
        for h in hips: w=w.cut(ycyl(7.4,0,40,h,hz))
        for h in idl: w=w.fuse(ycyl(11,8,yi,h,hz))
        w=w.cut(ycyl(12,0,40,f*sx,sz)); w=w.cut(ycyl(M["peg_d"]+.4,yi,yi+M["peg_h"]+.3,f*(sx-11.2+M["peg_from_end"]),sz))
        a,b=sorted((f*(sx-11.2+M["clip_from_end"]-1),f*(sx-11.2+M["len"]+1))); w=w.cut(box(a,b,yi,yi+1.2,sz-12,sz+12))
        # komora ogniw: scianka odsunieta do y 18,75..21 nad taca
        w=w.cut(box(-38.5,38.5,0,18.75,bz,120)).fuse(box(-41,41,18,21,B["tray_z"],B["br_top"][1]).cut(box(-38.5,38.5,0,18.75,bz,120)))
        # uwaga: sruby M3 przechodza przez scianke
        xs=f*(sx-11.2+M["mount_from_end"])
        for q in(-1,1): w=w.cut(ycyl(3.4,0,40,xs,sz+q*M["mount_spacing"]/2))
        it={"scianka":w}
        a,b=sorted((f*(sx-11.2),f*(sx-11.2+M["gearbox_len"]))); m=box(a,b,yi-M["t"],yi,sz-11.25,sz+11.25).fuse(ycyl(5.4,yi,23.8,f*sx,sz)); a,b=sorted((f*(sx-11.2+37),f*(sx-11.2+M["len"]))); it["silnik"]=m.fuse(box(a,b,yi-M["t"]+1,yi-1,sz-9.75,sz+9.75))
        for i,q in enumerate((-1,1)): it[f"sruba{i}"]=ycyl(3,yi-M["t"]-4,yo,xs,sz+q*M["mount_spacing"]/2).cut(it["silnik"]).fuse(ycyl(5.5,yo,yo+3,xs,sz+q*M["mount_spacing"]/2))
        it["zebnik"]=ycyl(21,22.5,27.5,f*sx,sz).fuse(ycyl(11,15,22.5,f*sx,sz)).cut(ycyl(5.5,14,23.8,f*sx,sz))
        for h in idl: it[f"kolo{h}"]=ycyl(39,22.5,27.5,h,hz).cut(ycyl(6.4,20,30,h,hz)); it[f"os{h}"]=ycyl(10,yo,22.3,h,hz).fuse(ycyl(6,22.3,27.7,h,hz)).fuse(ycyl(10,27.7,29.5,h,hz))
        for k,v in it.items(): o[k+n]=v if sg>0 else v.mirror(V(0,0,0),V(0,1,0))
    y=yi; K=P["pico"]; az=B["deck_z"]+B["deck_t"]+1.5; o["poklad"]=box(-HL,HL,-y,y,B["deck_z"],B["deck_z"]+2.5); o["taca"]=box(-HL,HL,-yi,yi,B["tray_z"],bz)
    o["pico"]=box(K["x0"],K["x0"]+51,-10.5,10.5,az,az+8).fuse(box(K["x0"]-1.3,K["x0"],-4,4,az+2,az+5))
    for k in("driver","buck"): e=P[k]; o[k]=box(e["x0"],e["x0"]+e["len"],-e["w"]/2,e["w"]/2,az,az+e["h"])
    for i in(0,1): o[f"ogniwo{i}"]=C.xcyl(18.5,-32.75,32.75,(i*2-1)*9.25,bz+9.25)
    s0=HL+N["standoff"]; w=N["w_max"]/2; z0=N["z0"]; pl=box(HL-4,HL,-w,w,bz,z0+20)
    for i in(-1,1):
        for j in(-1,1): pl=pl.fuse(C.xcyl(4,HL,s0,i*20,z0+10+j*8))
    o["plytka_montazowa"]=pl.cut(box(HL-5,HL,yi,yo,bz,113)).cut(box(HL-5,HL,-yo,-yi,bz,113)); q=box(s0,s0+1.6,-21.5,21.5,z0,z0+20)
    for i in(-1,1): q=q.fuse(C.xcyl(16,s0+1.6,s0+15,i*13,z0+10))
    o["czujnik"]=q; o["wtyczka"]=box(s0-.7,s0+2.3,-5.5,5.5,z0-17,z0); return o
def hit(A,X,skip=()):
    r=[]
    for a in A:
        for b in X:
            if (a,b) in skip or not A[a].BoundBox.intersect(X[b].BoundBox): continue
            v=A[a].common(X[b]).Volume
            if v>.01: r.append((a,b,round(v,2)))
    return r
