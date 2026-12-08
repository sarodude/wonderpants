import geom, sys, json, itertools
zc = float(sys.argv[1])  # now seam angle in degrees
geom.P["seam_deg"] = zc
parts = geom.build()
MOV = ['Door20_Right','Door21_Left','Seal73','Lever24','Lever25','Lever24_Aft','Lever25_Aft']
STAT = ['FixedShell','Seal74','Wheel15','Bulkhead17','Bulkhead18','Brackets50_51','Brackets50_51_Aft','CableCasing65','CableCasing65_Aft','Strut13','BracketA','Axle16']
SAME = {frozenset(x) for x in [('Door20_Right','Lever24'),('Door20_Right','Lever24_Aft'),('Door21_Left','Lever25'),('Door21_Left','Lever25_Aft'),
        ('Seal73','Lever25'),('Seal73','Lever25_Aft'),('Seal73','Door21_Left'),('Lever24','Lever24_Aft'),('Lever25','Lever25_Aft')]}
def hits(beta):
    try:
        ps = geom.posed(parts, beta)
    except ValueError:
        return ['linkage cannot reach']
    out = []
    for a in MOV:
        for b in STAT + MOV:
            if a >= b and b in MOV: continue
            if a == b or frozenset((a, b)) in SAME: continue
            v = ps[a].intersect(ps[b]).Volume()
            if v > 2e-5: out.append((a, b, round(v, 4)))
    return out
# walk up in 2 deg steps then refine
last_ok = 0
for b in range(6, 90, 6):
    h = hits(b)
    if h:
        lo, hi = last_ok, b
        while hi - lo > 0.5:
            m = (lo + hi) / 2
            if hits(m): hi = m
            else: lo = m
        last_ok = lo; first_hit = h; break
    last_ok = b
ps = geom.posed(parts, last_ok)
d = ps['Door20_Right'].BoundingBox(); d2 = ps['Door21_Left'].BoundingBox()
ez = geom.seam_point(0.0)[1]
res = dict(seam_deg=zc, edge_z_mid=round(ez, 2), edge_z_fwd=round(geom.seam_point(9.0)[1], 2), edge_z_aft=round(geom.seam_point(-9.0)[1], 2), beta_max=round(last_ok, 1), stopped_by=first_hit[:3] if last_ok < 86 else None,
           tire_below_edge=round(geom.P['tire_R'] + ez, 2),
           door_low_z=round(min(d.zmin, d2.zmin), 2), door_clear_ground=round(min(d.zmin, d2.zmin) + geom.P['tire_R'], 2),
           open_width=round(max(d.xmax, -d2.xmin) * 2, 1),
           door_height=round(ez - geom.fairing_section(0.0)[1] + geom.fairing_section(0.0)[2], 2))
print(json.dumps(res), flush=True)
