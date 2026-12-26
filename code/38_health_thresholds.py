"""H3 at nine thresholds of the filter score, for the supplement.

python3 code/38_health_thresholds.py [OUT]
"""
import importlib, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); F = importlib.import_module('12_flags')

def one(t):
    M, H = A.data()
    u = A.h3_units(H, F.wide('flag', t)); r = A.h3(u)
    return dict(threshold=t, women=u.y[u.female == 1].mean(), men=u.y[u.female == 0].mean(), **{k: r[k] for k in ('estimate', 'low', 'high', 'p', 'p_difference', 'units')})

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A.ROOT, 'output', 'checks')
    with ProcessPoolExecutor(3) as e: r = pd.DataFrame(e.map(one, [float(x) for x in np.round(np.arange(.1, .91, .1), 1)]))
    r.to_csv(f'{out}/thresholds_h3.csv', index=False); print(r.round(4).to_string(index=False))
