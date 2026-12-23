"""Kinematyka nogi: trzpien sztywne w belce dolnej, slizga sie w otworze dysku."""
import json, pathlib, numpy as np
from szpikulec import FOOT_Y
P=json.loads((pathlib.Path(__file__).parent.parent/"params.json").read_text(encoding="utf-8"))
def foot(r,phi,p=P):
    """polozenie stopy wzgledem polozenia srodkowego osi biodra + katy (yaw,pitch)"""
    x,z,d=r*np.cos(phi),r*np.sin(phi),p["rod_len"]
    yaw=np.arctan2(-x,d); pit=np.arctan2(-z,np.hypot(x,d))
    R=p["beam_len"]*np.cos(pit)+FOOT_Y
    return R*np.sin(yaw), p["hip_y"]+R*np.cos(yaw), p["beam_len"]*np.sin(pit), yaw, pit
if __name__=="__main__":
    f=np.linspace(0,2*np.pi,721)
    for r in P["crank_holes"]:
        x,y,z,a,b=foot(r,f)
        slide=np.hypot(P["rod_len"],r)-P["rod_len"]
        tilt=np.degrees(np.arctan(r/P["rod_len"]))
        sense=np.sign(np.sum(x[:-1]*np.diff(z)-z[:-1]*np.diff(x)))
        # praca: ciezar 4 N * d(z stopy)/d(phi), noga w fazie podporu
        M=4*np.max(np.abs(np.gradient(z,f)))
        print(f"r={r}: krok X={np.ptp(x):.1f} skok Z={np.ptp(z):.1f} uciecz.Y={np.ptp(y):.1f} yaw+-{np.degrees(a.max()):.1f} pitch+-{np.degrees(b.max()):.1f} poslizg trzpienia={slide:.1f} przechyl={tilt:.1f} zwrot={'zgodny' if sense>0 else 'przeciwny'} M~{M:.0f} Nmm; Y stopy max={y.max():.1f}; luz miedzy stopami={P['hip_pitch_x']-np.ptp(x):.1f}")
