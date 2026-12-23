"""blender -b -P scena.py -- <folder siatek> [podglad|gotowe] [ujecie ...]: scena i obrazy robota ANT. Wydruki miedziane, ogniwa i silniki niebieskie."""
import bpy, sys, math, pathlib, numpy as np
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index("--")+1:]; R=pathlib.Path(A[0]); FIN=A[1]=="gotowe"; OUT=pathlib.Path(__file__).resolve().parent; UJ=A[2:] or ["przod","tyl","naped"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; S=np.load(R/"blender.npz"); D=np.load(R/"calosc.npz"); FAZA=0; SK=.01      # 1 jednostka = 100 mm
DRUK_OS=dict(scianka=1,poklad=1,taca=1,rozporka=1,dysk=1,kolo_posrednie=1,zebnik=1,przod_czujnika=2,os_kola=2,sworzen_pionowy=2,szpikulec=0,zwrotnica=0,zatyczka=0,belka_gorna=2,belka_dolna_z_trzpieniem=2,sworzen_poziomy=2)      # os prostopadla do warstw
def mat(n,kol,metal=0,szorst=.45,lak=0,warstwy=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=next(x for x in N if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*kol,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=szorst
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value=lak; b.inputs["Coat Roughness"].default_value=.12
    if warstwy is not None:      # slady warstw 0,2 mm i lekko rozne odcienie czesci
        t=N.new("ShaderNodeTexCoord"); s=N.new("ShaderNodeSeparateXYZ"); L.new(t.outputs["Object"],s.inputs[0]); k=N.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=2*math.pi/.2; L.new(s.outputs[warstwy],k.inputs[0]); q=N.new("ShaderNodeMath"); q.operation="SINE"; L.new(k.outputs[0],q.inputs[0])
        z=N.new("ShaderNodeBump"); z.inputs["Strength"].default_value=.22; z.inputs["Distance"].default_value=.0004; L.new(q.outputs[0],z.inputs["Height"]); L.new(z.outputs["Normal"],b.inputs["Normal"])
        o=N.new("ShaderNodeObjectInfo"); r=N.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=.9; r.inputs["To Max"].default_value=1.08; L.new(o.outputs["Random"],r.inputs["Value"]); h=N.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value=(*kol,1); L.new(r.outputs["Result"],h.inputs["Value"]); L.new(h.outputs["Color"],b.inputs["Base Color"])
    return m
MI=[mat(f"miedziany filament {i}",(.63,.25,.125),.9,.34,warstwy=i) for i in range(3)]
NIE=mat("niebieski, silniki",(.012,.09,.62),0,.34,.35); OGN=mat("niebieski, ogniwa",(.006,.075,.62),0,.32,.4); STAL=mat("stal",(.62,.63,.65),1,.28); CZ=mat("czarny plastik",(.018,.018,.02),0,.42); PCBZ=mat("plytka zielona",(.012,.17,.06),0,.35,.4); PCBN=mat("plytka granatowa",(.012,.05,.2),0,.35,.4); SR=mat("srebrny",(.75,.76,.78),1,.3)
F_=lambda *a:a
def dobor(k,c):      # lista materialow i numer materialu dla srodkow trojkatow c (uklad czesci)
    n=len(c); o=np.zeros(n,int)
    if k in DRUK_OS: return [MI[DRUK_OS[k]]],o
    if k=="silnik": return [NIE,STAL],(c[:,1]>16.4).astype(int)
    if k.startswith("ogniwo"): m=c[:,0].mean(); return [OGN,STAL],(abs(c[:,0]-m)>32.7).astype(int)
    if k.startswith("koszyk"): return [CZ],o
    if k=="hc_sr04": return [PCBN,SR,CZ],np.where(c[:,0]>125.9,np.where((c[:,2]<97.2)&(abs(c[:,1])<5.4),2,1),0)
    if k=="pico": z=c[:,2]; return [PCBZ,SR],(z>z.min()+1.05).astype(int)
    if k in("sterownik","przetwornica"): z=c[:,2]; return [PCBN,CZ],(z>z.min()+1.65).astype(int)
    if k=="sruby_m3": return [STAL],o
    return [CZ],o
def siatka(k):
    v,f=S["v_"+k].astype(float),S["f_"+k]; m=bpy.data.meshes.new(k); m.from_pydata(v.tolist(),[],f.tolist()); M,i=dobor(k,v[f].mean(1)); [m.materials.append(x) for x in M]; m.polygons.foreach_set("material_index",i.astype("i4")); m.polygons.foreach_set("use_smooth",np.ones(len(f),bool)); m.update()
    m.set_sharp_from_angle(angle=math.radians(28)); return m
B={}; dno=1e9; kol=bpy.data.collections.new("ANT"); sc.collection.children.link(kol)
for n,k,M in zip(D["n"],D["k"],D["M"][FAZA]):
    k=str(k); dno=min(dno,(S["v_"+k]@M[2,:3]+M[2,3]).min())
for n,k,M in zip(D["n"],D["k"],D["M"][FAZA]):
    k=str(k); B[k]=B.get(k) or siatka(k); o=bpy.data.objects.new(str(n),B[k]); kol.objects.link(o); o.matrix_world=Matrix.Scale(SK,4)@Matrix.Translation((0,0,-dno))@Matrix(M.tolist())
# tlo i swiatla
v=[(x,y,0) for y in(-60,60) for x in(-60,60)]; m=bpy.data.meshes.new("podloga"); m.from_pydata(v,[],[(0,1,3,2)]); o=bpy.data.objects.new("podloga",m); sc.collection.objects.link(o); m.materials.append(mat("podloga",(.2,.205,.215),0,.38))
w=bpy.data.worlds.new("tlo"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.42,.46,.52,1); w.node_tree.nodes["Background"].inputs[1].default_value=.35
def swiatlo(n,p,cel,W,wym,kol=(1,1,1)):
    l=bpy.data.lights.new(n,"AREA"); l.energy=W; l.shape="RECTANGLE"; l.size,l.size_y=wym; l.color=kol; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(cel)-Vector(p)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; return o
osw=[("glowne",(4.5,-4.5,6),420,(3.5,3.5),(1,.95,.88)),("wypelnienie",(1.5,6,3.5),170,(5,3),(.82,.9,1)),("krawedz",(-6,.5,4),300,(1.2,5),(.95,.97,1)),("gora",(0,0,7),160,(5,2.5),(1,1,1))]
OBR=bpy.data.objects.new("swiatla",None); sc.collection.objects.link(OBR)
for n,p,W,q,c in osw: swiatlo(n,p,(0,0,.7),W,q,c).parent=OBR
# kamery: polozenie, cel, ogniskowa, obrot swiatel, przyslona
KAM=dict(przod=((6.1,-4.9,3.3),(.12,-.05,.60),68,0,11),tyl=((-5.5,-5.4,3.8),(-.05,-.08,.58),68,-75,11),naped=((1.3,-5.2,1.75),(.05,-.3,.72),80,-25,8),gora=((.9,-2.6,6.4),(0,0,.8),70,0,11))
r=sc.render; r.engine="CYCLES"; r.resolution_x,r.resolution_y=1920,1280; r.resolution_percentage=100 if FIN else 45; cy=sc.cycles; cy.samples=320 if FIN else 48; cy.use_denoising=True; cy.max_bounces=8; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.25
try:
    pr=bpy.context.preferences.addons["cycles"].preferences
    for t in("OPTIX","CUDA"):
        try: pr.compute_device_type=t; pr.get_devices(); g=[d for d in pr.devices if d.type==t]
        except Exception: g=[]
        if g: [setattr(d,"use",d.type==t) for d in pr.devices]; cy.device="GPU"; break
    print("WYNIK urzadzenie",cy.device,pr.compute_device_type)
except Exception as e: print("WYNIK GPU niedostepne",e)
for n,(p,c,f,ob,ap) in KAM.items():
    k=bpy.data.cameras.new(n); k.lens=f; k.dof.use_dof=True; k.dof.focus_distance=(Vector(p)-Vector(c)).length-.35; k.dof.aperture_fstop=ap; o=bpy.data.objects.new("kamera_"+n,k); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(c)-Vector(p)).to_track_quat("-Z","Y").to_euler()
sc.camera=bpy.data.objects["kamera_przod"]
if FIN: bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"ANT.blend"),compress=True)
for n in UJ:
    sc.camera=bpy.data.objects["kamera_"+n]; OBR.rotation_euler=(0,0,math.radians(KAM[n][3])); r.filepath=str((OUT if FIN else R)/f"ANT_{n}.png"); bpy.ops.render.render(write_still=True); print("WYNIK",r.filepath,flush=True)
