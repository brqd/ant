"""Przekroj osadzenia osi dysku (kolo posrednie tak samo, bez otworow trzpienia)."""
import json, pathlib, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Polygon
H=pathlib.Path(__file__).parent; P=json.loads((H.parent/"params.json").read_text(encoding="utf-8")); F,T,Q=P["platform"],P["fit"],P["leg"]
fig,a=plt.subplots(figsize=(15,9)); R=lambda y0,y1,z0,z1,**k:[a.add_patch(Rectangle((y0,s*z0 if s>0 else -z1),y1-y0,z1-z0,**k)) for s in(1,-1)]
r=F["axle_d"]/2; rp=r+T["press"]/2; rl=r+T["loose"]/2; rf=F["axle_flange_d"]/2; yt,yf=F["axle_tip_y"],F["axle_flange_y"]; rr,hr=F["axle_recess"][0]/2,F["axle_recess"][1]; q=P["crank_r"]; hb,ri=F["spokes"]["hub_r"],F["spokes"]["rim_r"]; w=dict(fc="#d5d5d5",ec="#555",hatch="//"); d=dict(fc="#f3d9a4",ec="#8a6510",hatch="\\\\")
R(14,yt,F["axle_push_d"]/2,13,**w); R(yt,18,rp,13,**w); R(18,F["boss_y"],rp,F["boss_d"]/2,**w)
for s in(1,-1):
    z=lambda *v:[s*q for q in v]
    if s<0: a.add_patch(Polygon([(22.5,-rl),(27.5-hr,-rl),(27.5-hr,-rr),(27.5,-rr),(27.5,-hb),(22.5,-hb)],**d)); a.add_patch(Rectangle((22.5,-16),5,16-ri,**d))
    else:
        c=P["hole"]["throat_d"]/2; e=c+2.5*np.tan(np.arctan(q/20)+np.radians(P["hole"]["cone_extra_deg"])); a.add_patch(Polygon([(22.5,rl),(27.5-hr,rl),(27.5-hr,rr),(27.5,rr),(27.5,q-e),(25,q-c),(22.5,q-e)],**d)); a.add_patch(Polygon([(22.5,q+e),(25,q+c),(27.5,q+e),(27.5,16),(22.5,16)],**d))
a.add_patch(Polygon([(yt,-r),(yf,-r),(yf,-rf),(yf+F["axle_flange_t"],-rf),(yf+F["axle_flange_t"],rf),(yf,rf),(yf,r),(yt,r)],fc="#9a9a9a",ec="k",lw=1.6,zorder=5))
pv=np.array([45,0.]); v=np.array([-20,q])/np.hypot(20,q); n=np.array([v[1],-v[0]]); L=np.hypot(20,q)+P["rod_over"]; a.add_patch(Polygon([pv+v*L+n*2,pv+v*10+n*2,pv+v*10-n*2,pv+v*L-n*2],fc="#3fa34d",ec="#143d19",lw=1.4,zorder=6))
def lab(t,p,q): a.annotate(t,p,q,fontsize=13,ha="center",va="center",zorder=9,arrowprops=dict(arrowstyle="-"),bbox=dict(fc="w",ec="#888",pad=3))
lab("dno otworu: oś dalej nie wejdzie",(yt,-1.5),(10.5,-6.5)); lab("otworek Ø2\ndo wypchnięcia osi",(14.3,0),(10,0)); lab("na wcisk w ściance",(18.5,-2),(14,-15)); lab("koło obraca się z luzem\n(0,4 na średnicy)",(24.5,-2.1),(25,-9.5)); lab("kryza, schowana 0,6 w kole",(yf+.8,-2.2),(34,-6)); lab("zawsze zostaje luz 0,5\nwzdłuż osi",(yf-.1,-2.6),(34,-12.5)); lab("trzpień nogi",(29,5.6),(34,9)); lab("ścianka",(16,9),(10,10)); lab("dysk",(25,11.5),(24.5,15))
a.plot([9,34],[0,0],"-.",color="#06c",lw=.9,zorder=8); a.set_xlim(6,38); a.set_ylim(-17,17); a.set_aspect("equal"); a.set_xlabel("odległość od osi robota [mm]"); a.set_title("Osadzenie osi: tak samo dla dysków i kół pośrednich",fontsize=15); plt.tight_layout(); plt.savefig(H/"przekroj_osi.png",dpi=80)
