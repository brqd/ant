"""Projekty 3MF dla Anycubic Slicer Next (Kobra X): obiekty, stoly i ustawienia druku dla kazdej czesci.
python projekt3mf.py opis.json     (format opisu: SKILL.md). Wymaga numpy. Sciezki w opisie sa liczone od miejsca pliku opisu."""
import json, math, pathlib, sys, zipfile, numpy as np
PROFIL=pathlib.Path(__file__).resolve().parent.parent/"ustawienia_kobra_x.json"; STOL=260; KROK=STOL*1.2; ODST=6      # KROK: odstep stolow w slicerze
RODZAJE={"pelne":(4,"100%","rectilinear"),"mocne":(4,"40%","gyroid"),"zwykle":(3,"25%","gyroid")}      # obrysy, wypelnienie, wzor
def ustawienia(rodzaj="zwykle",brzeg=False,podpory=False,inne=None,profil=PROFIL):
    """ustawienia czesci; dno i gora tak samo grube jak sciany boczne, liczac w pelnych warstwach"""
    n,w,wz=RODZAJE[rodzaj]; d=json.loads(pathlib.Path(profil).read_text(encoding="utf-8")); h=float(d["layer_height"]); o,i=float(d["outer_wall_line_width"]),float(d["inner_wall_line_width"])
    k=math.ceil((o+(n-1)*(i-h*(1-math.pi/4)))/h-.25); u=dict(wall_loops=n,top_shell_layers=k,bottom_shell_layers=k,top_shell_thickness=0,bottom_shell_thickness=0,sparse_infill_density=w,sparse_infill_pattern=wz)
    if brzeg: u.update(brim_type="outer_only",brim_width=5)
    if podpory: u.update(enable_support=1,support_type="tree(auto)",support_on_build_plate_only=1,support_threshold_angle=15)
    return {**u,**(inne or {})}
def stl(plik):
    """siatka STL (binarny) ustawiona srodkiem w 0,0 i spodem na stole; zwraca punkty, trojkaty, wymiary"""
    b=pathlib.Path(plik).read_bytes(); t=np.frombuffer(b[84:],dtype=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")]))["v"].reshape(-1,3).astype(float)
    lo,hi=t.min(0),t.max(0); t-=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]; v,i=np.unique(t.round(5),axis=0,return_inverse=True); return v,i.reshape(-1,3),hi-lo
def uloz(cz,B,U):
    """rzedami, od najglebszych; zwraca (nazwa, x, y, obrot 90) wzgledem srodka stolu"""
    L=[]
    for n,k in cz.items():
        m=5 if U[n].get("brim_type")=="outer_only" else 0; w,d=B[n][2][:2]+2*m; o=w<d
        if o: w,d=d,w
        L+=[(d,w,n,o)]*k
    L.sort(key=lambda q:(-q[0],q[2])); R=[]; x=y=h=0; S=STOL-6
    for d,w,n,o in L:
        if x and x+w>S: y+=h+ODST; x=h=0
        R.append([n,x+w/2,y+d/2,o,w,d]); x+=w+ODST; h=max(h,d)
    sx,sy=max(r[1]+r[4]/2 for r in R),max(r[2]+r[5]/2 for r in R); assert sx<=S and sy<=S,f"nie miesci sie na stole ({sx:.0f} x {sy:.0f}): {cz}"
    return [(n,x-sx/2,y-sy/2,o) for n,x,y,o,_,_ in R]
XM='<?xml version="1.0" encoding="UTF-8"?>\n'; MOD=XM+'<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
REL='http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'
def projekt(f,stoly,B,U,profil=PROFIL):
    """f: plik .3mf; stoly: lista {czesc: sztuk}; B: czesc -> stl(); U: czesc -> ustawienia druku"""
    f=pathlib.Path(f); nazwa=f.stem
    cz=list(dict.fromkeys(n for c in stoly for n in c)); ID={n:2*i+2 for i,n in enumerate(cz)}; kol=math.ceil(math.sqrt(len(stoly))); poz=[]; pl=[]; ile={n:0 for n in cz}; ident=100
    for s,c in enumerate(stoly):       # nazwa stolu zostaje pusta: z nazwa slicer 2.0.0.7 uruchomiony z wiersza polecen sie zawiesza
        ox,oy=(s%kol)*KROK+STOL/2,-(s//kol)*KROK+STOL/2; mi=""
        for n,x,y,o in uloz(c,B,U):
            r="0 1 0 -1 0 0 0 0 1" if o else "1 0 0 0 1 0 0 0 1"; poz.append(f'  <item objectid="{ID[n]}" p:UUID="{len(poz)+2:08x}-b1ec-4553-aec9-835e5b724bb4" transform="{r} {ox+x:.4f} {oy+y:.4f} 0" printable="1"/>'); ident+=1
            mi+=f'    <model_instance>\n      <metadata key="object_id" value="{ID[n]}"/>\n      <metadata key="instance_id" value="{ile[n]}"/>\n      <metadata key="identify_id" value="{ident}"/>\n    </model_instance>\n'; ile[n]+=1
        pl.append(f'  <plate>\n    <metadata key="plater_id" value="{s+1}"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <metadata key="filament_maps" value="1 1 1 1"/>\n{mi}  </plate>\n')
    ob="".join(f'  <object id="{ID[n]}" p:UUID="{ID[n]:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <components>\n    <component p:path="/3D/Objects/{n}.model" objectid="{ID[n]-1}" p:UUID="{ID[n]:04x}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n' for n in cz)
    ms=XM+"<config>\n"+"".join(f'  <object id="{ID[n]}">\n    <metadata key="name" value="{n}"/>\n    <metadata key="extruder" value="1"/>\n'+"".join(f'    <metadata key="{k}" value="{v}"/>\n' for k,v in U[n].items())+f'    <part id="{ID[n]-1}" subtype="normal_part">\n      <metadata key="name" value="{n}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n    </part>\n  </object>\n' for n in cz)+"".join(pl)+"</config>\n"
    with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",XM+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>')
        z.writestr("_rels/.rels",XM+f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{REL}"/>\n</Relationships>')
        z.writestr("3D/3dmodel.model",MOD+f' <metadata name="Application">BambuStudio-2.0.0.7</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{nazwa}</metadata>\n <resources>\n{ob} </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'+"\n".join(poz)+"\n </build>\n</model>\n")
        z.writestr("3D/_rels/3dmodel.model.rels",XM+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+"".join(f' <Relationship Target="/3D/Objects/{n}.model" Id="rel-{i+1}" Type="{REL}"/>\n' for i,n in enumerate(cz))+"</Relationships>")
        for n in cz:
            v,t,_=B[n]; z.writestr(f"3D/Objects/{n}.model",MOD+f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n  <object id="{ID[n]-1}" p:UUID="{ID[n]:04x}0000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n'+"".join('     <vertex x="%.6g" y="%.6g" z="%.6g"/>\n'%tuple(q) for q in v)+"    </vertices>\n    <triangles>\n"+"".join('     <triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(q) for q in t)+"    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n")
        z.writestr("Metadata/model_settings.config",ms); z.write(profil,"Metadata/project_settings.config")
    print("WYNIK",f.name,"stolow",len(stoly),"czesci",sum(ile.values()))
def z_opisu(plik):
    plik=pathlib.Path(plik).resolve(); D=json.loads(plik.read_text(encoding="utf-8")); K=plik.parent; pr=K/D["profil"] if D.get("profil") else PROFIL
    B={n:stl(K/c["stl"]) for n,c in D["czesci"].items()}; U={n:ustawienia(c.get("rodzaj","zwykle"),c.get("brzeg",False),c.get("podpory",False),c.get("inne"),pr) for n,c in D["czesci"].items()}
    for n,s in D["projekty"].items(): projekt(K/f"{n}.3mf",s,B,U,pr)
if __name__=="__main__": z_opisu(sys.argv[1])
