import sys,os; sys.path.insert(0,os.path.dirname(os.environ["JOB_PY"])); from robot import *
j=os.environ["JOB"]; ST=static()
if j=="stat":
    print("bryly niepoprawne",[k for k,v in ST.items() if not v.isValid()])
    print("KOLIZJE statyczne:",[(a,b,round(v,2)) for a,b in itertools.combinations(ST,2) if ST[a].BoundBox.intersect(ST[b].BoundBox) and (v:=ST[a].common(ST[b]).Volume)>.01])
    doc=App.newDocument("robot_kontrola")
    def add(k,s): o=doc.addObject("Part::Feature",k); o.Shape=s
    for k,v in ST.items(): add(k,v)
    for R in(0,1):
        for i,h in enumerate(hips):
            ph=math.pi/4+math.pi*(i%2)+math.pi*R; add(f"dysk_{'LP'[R]}{i}",disc(h,ph,R)); add(f"noga_{'LP'[R]}{i}",Part.makeCompound(list(leg(h,ph,R).values())))
    doc.recompute(); doc.saveAs(os.path.join(os.path.dirname(os.environ["JOB_PY"]),"robot_kontrola.FCStd"))
else:
    k=int(j); bad={}
    for n in range(k,24,6):
        ph=2*math.pi*n/24
        for h,R in((108,1),(108,0),(36,1),(-108,0),(36,0),(-36,1),(-36,0),(-108,1)):
            L=leg(h,ph,R); D=disc(h,ph,R); A={**L}
            for t in hit(A,ST)+hit(A,{"dysk":D}): bad.setdefault(t[:2],[]).append((n*15,h,"LP"[R],t[2]))
            if h==108: 
                for t in hit({"dysk":D},{a:b for a,b in ST.items() if not a.startswith("kolo")}): bad.setdefault(t[:2],[]).append((n*15,h,"LP"[R],t[2]))
        for t in hit(leg(108,ph,1),leg(36,ph+math.pi,1)): bad.setdefault(("sasiad",)+t[:2],[]).append((n*15,t[2]))
    print("czesc",k,"KOLIZJE:",bad)
