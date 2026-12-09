
# --------------------------------------------------------------------------------------------
# Parameters: (key, default, unit, group, description).  Lengths in inches.
# --------------------------------------------------------------------------------------------
PARAMS = [
    ('door_open_deg', 0.0, '(degrees)', 'Motion', 'Link swing (0 = closed, 90 = links horizontal). The slider sets this.'),
    ('beta_max', 90.0, '(degrees)', 'Motion', 'Slider / animation limit. Use "Find max opening" to see what is clear.'),

    ('link_L', 3.25, '(inches)', 'Clamshell', 'Link length = how far each shell moves out AND up at 90 deg'),
    ('pivT_x', 3.1, '(inches)', 'Clamshell', 'Outer link pivot: distance out from the centreline'),
    ('pivT_dz', -0.55, '(inches)', 'Clamshell', 'Outer link pivot: height relative to the split line'),
    ('pivI_dx', -1.2, '(inches)', 'Clamshell', 'Inner link pivot, relative to the outer one (sideways). Keep the pair from lining up with the links'),
    ('pivI_dz', -0.8, '(inches)', 'Clamshell', 'Inner link pivot, relative to the outer one (height)'),
    ('drive_arm', 1.0, '(inches)', 'Clamshell', 'Drive arm on the front outer links (points inboard when closed)'),
    ('pushrod_len', 3.0, '(inches)', 'Clamshell', 'Pushrods from the sliding yoke to the drive arms'),
    ('tail_station_y', -11.5, '(inches)', 'Clamshell', 'Third (tail) link station, aft face of its bulkhead (negative = aft of axle); must have room for the links'),
    ('tail_links', 1.0, '(1 or 0)', 'Clamshell', '1 = third link station in the tail (recommended), 0 = front and rear only'),

    ('bh17_y', 7.6, '(inches)', 'Bulkheads', 'Front bulkhead: position of its aft face'),
    ('bh18_y', -8.1, '(inches)', 'Bulkheads', 'Rear bulkhead: position of its aft face'),
    ('bh_t', 0.5, '(inches)', 'Bulkheads', 'Bulkhead thickness'),

    ('axle_station_mm', 20.077, '(mm)', 'Fairing', 'Axle position along the pant in your mold coordinates (Z); default = widest section'),
    ('fit_to_tire', 1.0, '(1 or 0)', 'Fairing', '1 = scale the fairing and set axle height from the tire and the two clearances below; 0 = use fairing_scale and axle_above_split_mm'),
    ('tire_top_clear', 0.75, '(inches)', 'Fairing', 'Gap from top of tire to inside of fairing (fit_to_tire = 1)'),
    ('tire_bottom_clear', 0.25, '(inches)', 'Fairing', 'Gap from bottom of tire to inside of the closed shells (fit_to_tire = 1)'),
    ('axle_above_split_mm', 0.0, '(mm)', 'Fairing', 'Axle height above the top/bottom split plane, real mm (used when fit_to_tire = 0)'),
    ('fairing_scale', 1.0, '(factor)', 'Fairing', 'Scale on the fairing shape, 1 = your scaled version (used when fit_to_tire = 0)'),
    ('shell_t', 0.110, '(inches)', 'Fairing', 'Shell wall (0.110 in = 2.8 mm, your print wall)'),

    ('strut_lean_deg', 36.9, '(degrees)', 'Wheel', 'Gear leg lean from vertical, leaning inboard from the axle (ASSUMED - set yours)'),
    ('tire_R', 7.0, '(inches)', 'Wheel', 'Tire radius (ASSUMED 5.00-5, about 14 in OD)'),
    ('tire_W', 5.0, '(inches)', 'Wheel', 'Tire width'),
    ('rim_R', 2.5, '(inches)', 'Wheel', 'Rim radius'),
]
DEFAULTS = {k: v for k, v, *_ in PARAMS}
