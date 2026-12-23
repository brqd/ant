"""freecadcmd siatki.py: gladkie siatki czesci do Blendera z bryl zapisanych przez 'przebuduj.sh model'. SIATKI=<plik wyjsciowy>"""
import os, pathlib, sys, traceback; sys.dont_write_bytecode=True
try:
    import Part, MeshPart, numpy as np
    W=pathlib.Path(os.environ["SIATKI"]); D={}
    A=pathlib.Path(__file__).resolve().parent.parent; sys.path[:0]=[str(A/"04_model_nogi"),str(A/"01_szkic_nogi")]; import czesci as C; S={}
    for f in sorted((W.parent/"bryly").glob("*.brep")): S[f.stem]=Part.Shape(); S[f.stem].importBrep(str(f))
    for k,(f,_,_) in C.CZESCI.items(): S[k]=f().Solids[0]
    S["sworzen_pionowy"]=C.yaw_pin(True).Solids[0]
    for k,s in S.items():
        m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.03,AngularDeflection=.15); p,t=m.Topology
        D["v_"+k]=np.array([tuple(q) for q in p],dtype="f4"); D["f_"+k]=np.array(t,dtype="i4")
    np.savez(str(W),**D); print("WYNIK siatek",len(D)//2,"trojkatow",sum(len(v) for k,v in D.items() if k[0]=="f"))
except Exception: traceback.print_exc()
