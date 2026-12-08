import geom, itertools, sys
parts = geom.build()
EXPECTED = {frozenset(p) for p in [
 ('Lever24','Bolt48'),('Lever25','Bolt42'),('Bolt26','Bulkhead17'),('Brackets50_51','Bulkhead17'),
 ('Strut13','Axle16'),('Axle16','Wheel15'),('BracketA','Axle16'),('BracketA','FixedShell'),('BracketA','Strut13'),
 ('CableCasing65','Bulkhead17'),('CableCasing65','FixedShell'),('CableWire63','CableCasing65'),('CableWire63','ShaftAssy'),
 ('Link37','ShaftAssy'),('Link36','ShaftAssy'),('Link37','Bolt48'),('Link36','Bolt42'),('Strut13','FixedShell'),
 ('Bulkhead17','FixedShell'),('Bulkhead18','FixedShell'),('Seal74','FixedShell'),('Brackets50_51','ShaftAssy'),
 ('Bolt26','Lever24'),('Bolt26','Lever25'),
 ('Door20_Right','Lever24'),
 ('Bolt26_Aft','Bulkhead18'),('Brackets50_51_Aft','Bulkhead18'),('CableCasing65_Aft','Bulkhead18'),('CableCasing65_Aft','FixedShell'),
 ('CableWire63_Aft','CableCasing65_Aft'),('CableWire63_Aft','ShaftAssy_Aft'),('CableWire63_Aft','Bulkhead18'),('Link37_Aft','ShaftAssy_Aft'),('Link36_Aft','ShaftAssy_Aft'),
 ('Link37_Aft','Bolt48_Aft'),('Link36_Aft','Bolt42_Aft'),('Brackets50_51_Aft','ShaftAssy_Aft'),('Bolt26_Aft','Lever24_Aft'),('Bolt26_Aft','Lever25_Aft'),
 ('Lever24_Aft','Bolt48_Aft'),('Lever25_Aft','Bolt42_Aft'),('Door20_Right','Lever24_Aft'),('Door21_Left','Lever25_Aft'),('Seal73','Lever25_Aft'),('CableCasing65','CableCasing65_Aft'),('Door21_Left','Lever25'),('Seal73','Lever25'),('Seal73','Door21_Left'),('Bulkhead17','CableWire63'),
]}
def bb(s): return s.BoundingBox()
def overl(a,b):
    A,B=bb(a),bb(b)
    return not (A.xmax<B.xmin or B.xmax<A.xmin or A.ymax<B.ymin or B.ymax<A.ymin or A.zmax<B.zmin or B.zmax<A.zmin)
angles=[float(a) for a in sys.argv[1:]] or [0,10,20,30,40,50,65]
for beta in angles:
    ps=geom.posed(parts,beta)
    hits=[]
    for (n1,s1),(n2,s2) in itertools.combinations(ps.items(),2):
        if frozenset((n1,n2)) in EXPECTED or not overl(s1,s2): continue
        v=s1.intersect(s2).Volume()
        if v>1e-4: hits.append((n1,n2,round(v,4)))
    print(beta, hits or 'clear', flush=True)
