import geom, sys
geom.P['leg_top_drop']=float(sys.argv[1]); geom.P['leg_taper_z']=float(sys.argv[2])
parts=geom.build()
for beta in [float(a) for a in sys.argv[3:]]:
    ps=geom.posed(parts,beta); out=[]
    for a in ['FixedShell','Seal74','Door20_Right','Door21_Left','Seal73','Wheel15','Bulkhead17']:
        for b in ['Lever24','Lever25']:
            if (a,b) in [('Door20_Right','Lever24'),('Door21_Left','Lever25'),('Seal73','Lever25')]: continue
            v=ps[a].intersect(ps[b]).Volume()
            if v>1e-5: out.append((a,b,round(v,4)))
    for a in ['FixedShell','Seal74','Wheel15','Door21_Left','Seal73']:
        v=ps[a].intersect(ps['Door20_Right']).Volume()
        if v>1e-5: out.append((a,'Door20',round(v,4)))
    for a in ['FixedShell','Seal74','Wheel15']:
        v=ps[a].intersect(ps['Door21_Left']).Volume()
        if v>1e-5: out.append((a,'Door21',round(v,4)))
    print(beta,out or 'clear',flush=True)
