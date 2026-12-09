
MOTION_KEYS = ('door_open_deg', 'beta_max')
GEOM_KEYS = [k for k, *_ in PARAMS if k not in MOTION_KEYS]

STATIONS = ('F', 'R', 'T')          # front bulkhead, rear bulkhead, tail
PART_NAMES = (['FixedShell', 'ShellRight', 'ShellLeft', 'Seal73', 'Bulkhead17', 'Bulkhead18', 'BulkheadTail',
               'Wheel15', 'Axle16', 'Strut13', 'BracketA', 'Yoke', 'CableWire', 'CableCasing',
               'PushrodR', 'PushrodL'] +
              ['Bracket_' + s for s in STATIONS] +
              [k + '_' + s for s in STATIONS for k in ('LinkTR', 'LinkIR', 'LinkTL', 'LinkIL')])
GROUPS = dict(ShellRight='R', ShellLeft='L', Seal73='L', Yoke='Y', CableWire='Y', PushrodR='K', PushrodL='K')
for _s in STATIONS:
    GROUPS.update({'LinkTR_' + _s: 'TR', 'LinkIR_' + _s: 'IR', 'LinkTL_' + _s: 'TL', 'LinkIL_' + _s: 'IL'})

COLORS = dict(FixedShell=(0.86, 0.87, 0.89), ShellRight=(0.95, 0.55, 0.15), ShellLeft=(0.95, 0.70, 0.20),
              Seal73=(0.15, 0.15, 0.15), Bulkhead17=(0.55, 0.70, 0.55), Bulkhead18=(0.55, 0.70, 0.55),
              BulkheadTail=(0.55, 0.70, 0.55), Wheel15=(0.25, 0.25, 0.27), Axle16=(0.6, 0.6, 0.6),
              Strut13=(0.5, 0.52, 0.55), BracketA=(0.6, 0.6, 0.6), Yoke=(0.2, 0.7, 0.35),
              CableWire=(0.8, 0.1, 0.1), CableCasing=(0.1, 0.1, 0.1), PushrodR=(0.85, 0.15, 0.15),
              PushrodL=(0.85, 0.15, 0.15), Bracket=(0.55, 0.55, 0.6), LinkTR=(0.25, 0.45, 0.85),
              LinkIR=(0.35, 0.60, 0.95), LinkTL=(0.25, 0.45, 0.85), LinkIL=(0.35, 0.60, 0.95))


def color_of(name):
    return COLORS.get(name, COLORS.get(name.split('_')[0], (0.7, 0.7, 0.7)))


# parts meant to touch / pass through each other (pins in bores, rods in guides, cable in casing...)
_EXPECTED = [('Strut13', 'Axle16'), ('Axle16', 'Wheel15'), ('BracketA', 'Axle16'), ('BracketA', 'FixedShell'),
             ('BracketA', 'Strut13'), ('Strut13', 'FixedShell'), ('Bulkhead17', 'FixedShell'),
             ('Bulkhead18', 'FixedShell'), ('BulkheadTail', 'FixedShell'),
             ('PushrodR', 'Yoke'), ('PushrodL', 'Yoke'), ('PushrodR', 'LinkTR_F'), ('PushrodL', 'LinkTL_F'),
             ('Yoke', 'Bracket_F'), ('CableWire', 'Yoke'), ('CableWire', 'CableCasing'),
             ('CableCasing', 'FixedShell'), ('CableCasing', 'Bracket_F'), ('CableWire', 'Bracket_F'),
             ('Seal73', 'ShellLeft')]
for _s in STATIONS:
    _EXPECTED += [('Bracket_' + _s, 'LinkTR_' + _s), ('Bracket_' + _s, 'LinkIR_' + _s),
                  ('Bracket_' + _s, 'LinkTL_' + _s), ('Bracket_' + _s, 'LinkIL_' + _s),
                  ('ShellRight', 'LinkTR_' + _s), ('ShellRight', 'LinkIR_' + _s),
                  ('ShellLeft', 'LinkTL_' + _s), ('ShellLeft', 'LinkIL_' + _s),
                  ('Bracket_' + _s, 'FixedShell'),
                  ('Bracket_' + _s, {'F': 'Bulkhead17', 'R': 'Bulkhead18', 'T': 'BulkheadTail'}[_s])]
EXPECTED = set(frozenset(p) for p in _EXPECTED)
SOFT = ('Seal73',)          # rubber keel strip: allowed to flex
RIGID = ('R', 'L', 'TR', 'TL', 'IR', 'IL', 'Y')
