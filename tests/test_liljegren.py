"""Compare scripts/liljegren.py with Liljegren's original C code (liljegren_c.c, as shipped in pywbgt).

Build the C code as a shared library first, e.g.
    python -m ziglang cc -shared -O2 -o lil.dll liljegren_c.c
then run
    python tests/test_liljegren.py path/to/lil.dll
Every June hour 2010-2024 in data/karachi_june_<year>.csv is compared.

The C code keeps solar radiation as a 32-bit float, so an input lying exactly on a
stability-class boundary (175, 675 or 925 W/m2) can drop just below it in C
(925.0 -> 924.99994) and select the neighbouring class. At such hours Python is given
the solar value C reports it used (solar_adj); the hours where that changes anything are listed.
"""
import ctypes as C
import glob
import sys
import os

import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.liljegren import calc_wbgt, MIN_SPEED, D_GLOBE

lib = C.CDLL(sys.argv[1])
f = C.c_float
I = C.c_int
lib.calc_wbgt.argtypes = [I, I, I, I, I, I, I, I,            # year .. second, gmt, avg
                          f, f, f, f, f, f, f, f, f, I, f, f,  # lat .. dT, urban, min_speed, d_globe
                          C.POINTER(f), C.POINTER(f), C.POINTER(f), C.POINTER(f), C.POINTER(f), C.POINTER(f)]
lib.calc_wbgt.restype = C.c_int

BOUNDARIES = (175.0, 675.0, 925.0)
worst, n, edge = 0.0, 0, []
for path in sorted(glob.glob('data/karachi_june_*.csv')):
    for r in pd.read_csv(path, parse_dates=['time']).itertuples():
        t = r.time
        args = (t.year, t.month, t.day, t.hour, t.minute, 5, 60, 24.8607, 67.0011,
                max(r.solar_wm2, 0.0), r.pressure_hpa, r.temp_c, max(r.rh_pct, 1.0), r.wind_ms)
        py = calc_wbgt(*args, zspeed=10.0, dt=-1.0, urban=1)
        out = [f() for _ in range(6)]
        c_args = args[:5] + (0,) + args[5:]                     # C takes seconds as well
        rc = lib.calc_wbgt(*c_args, 10.0, -1.0, 1, MIN_SPEED, D_GLOBE, *[C.byref(o) for o in out])
        assert rc == 0, (path, t)
        sol_c = out[1].value
        if args[9] in BOUNDARIES and sol_c != args[9]:  # C rounded the input below the boundary
            py = calc_wbgt(*args[:9], sol_c, *args[10:], zspeed=10.0, dt=-1.0, urban=1)
            edge.append(f'{t:%Y-%m-%d %H:%M} solar {args[9]:.0f} -> C {sol_c:.5f}')
        est, sol, tg, tnwb, tpsy, wbgt = (o.value for o in out)
        for a, b in ((py['Tg'], tg), (py['Tnwb'], tnwb), (py['Tpsy'], tpsy), (py['WBGT'], wbgt)):
            worst = max(worst, abs(a - b))
        n += 1
print(f'{n} hours compared, largest difference {worst:.4f} °C')
print(f'{len(edge)} hour(s) where C float rounding moved solar below a class boundary:', edge)
assert worst < 0.05
