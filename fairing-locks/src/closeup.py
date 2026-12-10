import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.argv=['x']
import render_lk as R
m=R.m
KEEP=('Rack','CrankR','CrankL','CouplerR','CouplerL','LinkTR_F','LinkTL_F','LinkIR_F','LinkIL_F','Bracket_F','CableWire')
fig=plt.figure(figsize=(16,6),dpi=80)
for i,d in enumerate((0.0, 100.0, m.D)):
    ax=fig.add_subplot(1,3,i+1,projection='3d')
    items=[(n,T) for n,T in R.pose(R.base_cut,d) if n in KEEP]
    R.draw(ax, items, 2, 90, ((-4,4),(5,14),(-4,3.2)), '%s\ncrank %.0f deg, rack moved %.2f in' % (m.lock_state(d).split(' (')[0], d, m.P['pinion_r']*math.radians(d)))
fig.suptitle('Rack (green) between the two pinions (yellow discs), looking aft: it stays in mesh over the whole travel', fontsize=13)
plt.subplots_adjust(left=0,right=1,top=0.86,bottom=0,wspace=0)
fig.savefig('rack_mesh_closeup.png')
