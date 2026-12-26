"""Share of simulated datasets in which the 95% interval contains the true difference, for the percentile bootstrap and for the interval from the t distribution. Usage: 15b_check_intervals.py DATASETS"""
import os; os.environ['OMP_NUM_THREADS'] = '1'; os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
import importlib, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = importlib.import_module('14_hypotheses'); T = A.T; M, H = A.data()
u0 = A.h3_units(H, pd.DataFrame(1., index=pd.unique(H.tid), columns=A.F.SMALL + A.F.LANGUAGE))
def one(seed):
    r = np.random.default_rng(seed); o = {}
    for name, draw in (('H1 and H2, normal effects', lambda: r.normal(5, 10, 25)), ('H1 and H2, skewed effects', lambda: r.exponential(10, 25) - 5)):
        d = draw(); t = T.paired(d, np.arange(25), B=999, seed=seed); h = stats.t.ppf(.975, 24) * d.std(ddof=1) / 5; o[name] = (t['boot_low'] <= 5 <= t['boot_high'], abs(d.mean() - 5) <= h)
    u = u0.copy(); c = u.condition.map({k: r.normal(0, 8) for k in u.condition.unique()}); u['y'] = 25 + 5 * u.female + c + r.normal(0, 1, len(u)) * 25 / np.sqrt(u.n); t = A.h3(u, B=999, seed=seed)
    h = stats.t.ppf(.975, t['clusters'] - 1) * t['se']; o['H3'] = (t['boot_low'] <= 5 <= t['boot_high'], abs(t['estimate'] - 5) <= h); return o
if __name__ == '__main__':
    with Pool(4) as p: R = p.map(one, range(int(sys.argv[1])), chunksize=25)
    for k in R[0]: print(k, 'bootstrap', round(np.mean([x[k][0] for x in R]), 3), 't distribution', round(np.mean([x[k][1] for x in R]), 3))
