"""Rysunek zatrzasku lacznika (sworznia pionowego): sworzen przed wcisnieciem i po wcisnieciu w kadlub. Wymiary z params.json."""
import json, math, pathlib, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.patches import Polygon, Rectangle, Circle
H=pathlib.Path(__file__).parent; P=json.loads((H.parent/"params.json").read_text(encoding="utf-8")); N,T,Q,B=P["snap"],P["fit"],P["leg"],P["body"]
r=P["yaw_pin_d"]/2; rh=r+T["press"]/2; w=N["slit_w"]/2; x0=N["slit_x"]+w; xa=N["ramp_x"]; xb=xa+N["ramp_len"]; L=B["br_top"][1]-B["br_top"][0]+1+Q["yaw_pin_in"]+T["yaw_axial"]; xt=L-N["tip_len"]; hb=N["step"]+T["press"]/2; e=N["step"]; xs=xb-N["ramp_len"]*e/hb; k=N["tip_scale"]
def sworzen(a,roz):
    sp=lambda x:roz*(x-x0)/(xb-x0); o=[(x0,0),(xa,sp(xa)),(xb,hb+sp(xb)),(xt,hb+sp(xt))]; d=hb+sp(L)
    for s in(1,-1): a.add_patch(Polygon([(0,s*0),(0,s*r)]+[(x,s*(r+q)) for x,q in o]+[(L,s*(w+(r-w)*k+d)),(L,s*(w+d))]+[(x,s*(w+q)) for x,q in o[::-1]]+[(x0-w,0)],fc="#9a9a9a",ec="#9a9a9a",zorder=5)); a.plot([0]+[x for x,_ in o]+[L,L]+[x for x,_ in o[::-1]],[s*r]+[s*(r+q) for _,q in o]+[s*(w+(r-w)*k+d),s*(w+d)]+[s*(w+q) for _,q in o[::-1]],"k",lw=1.6,zorder=6)
    t=np.linspace(-np.pi/2,np.pi/2,30); a.add_patch(Polygon(np.c_[x0-w*np.cos(t),w*np.sin(t)],fc="w",ec="none",zorder=5.5)); a.plot(x0-w*np.cos(t),w*np.sin(t),"k",lw=1.6,zorder=6); h=Q["yaw_pin_head_d"]/2; a.add_patch(Rectangle((-Q["yaw_pin_head_t"],-h),Q["yaw_pin_head_t"],2*h,fc="#9a9a9a",ec="k",lw=1.6,zorder=6))
def lab(a,t,p,q): a.annotate(t,p,q,fontsize=13,ha="center",va="center",zorder=9,arrowprops=dict(arrowstyle="-"),bbox=dict(fc="w",ec="#888",pad=3))
fig,(a,b)=plt.subplots(2,1,figsize=(15,15)); sworzen(a,N["splay"]); sworzen(b,0); wt=B["wall_t"]; z=L+.2
lab(a,f"rozcięcie {N['slit_w']} mm, na dnie zaokrąglone",(9,0),(9,-6.3)); lab(a,"stożek klinujący\n"+f"(+{hb:.1f} na stronę)",((xa+xb)/2,r+.25),(11,6.3)); lab(a,"zwężony koniec,\nłatwo trafia w otwór",(L-.4,-2.7),(20.5,-5.5)); lab(a,f"ramiona rozchylone\ndodatkowo o {N['splay']} na stronę",(xt,r+.4),(20,5.5)); lab(a,"przy ściance\nsworzeń jest pełny",(2,1),(2,6.6)); a.set_title("Sworzeń po wydrukowaniu (widok z góry)",fontsize=15)
for s in(1,-1):
    p=[(wt,rh),(xs,rh),(xb,rh+e),(z,rh+e),(z,0),(20.5,0),(20.5,6),(wt,6)]; b.add_patch(Polygon([(x,s*y) for x,y in p],fc="#b9c7d6",ec="#456",hatch="\\\\")); b.add_patch(Rectangle((0,rh if s>0 else -8),wt,8-rh,fc="#d5d5d5",ec="#555",hatch="//"))
lab(b,"ścianka",(2,7),(-1.5,7.3)); lab(b,"blok pokładu, tacy lub rozpórki",(9,5),(9,7.3)); lab(b,f"otwór ma ten sam stożek,\nszerszy o {e} na stronę",((xs+xb)/2,-rh-.15),(12,-7.2)); lab(b,"ramiona sprężynują na boki\ni dociągają łeb do ścianki",(xb+.6,-r-.2),(21,-7.2)); lab(b,"0,2 zapasu przy dnie",(z-.1,2.8),(21.3,7.3)); b.set_title("Po wciśnięciu w kadłub (przekrój)",fontsize=15)
for q in(a,b): q.set_xlim(-5,25); q.set_ylim(-8.8,8.8); q.set_aspect("equal"); q.set_xlabel("odległość od spodu łba [mm]")
plt.tight_layout(); plt.savefig(H/"zatrzask.png",dpi=80)
