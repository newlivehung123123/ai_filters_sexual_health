"""False positives and power of the H4 test in 16_c4_test.py, with simulated exclusions that also depend on page length. Uses the number, length and website type of real pages, and never reads the real exclusions. Usage: 20c_check_c4_test.py DATASETS"""
import os; os.environ['OMP_NUM_THREADS'] = '1'; os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
import importlib, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('20_check_minimum_pages'); B4 = importlib.import_module('16_c4_test'); REAL, NF = S.real(); MIN = (5, 10, 20, 30)
def one(a):
    seed, gap, sd = a; r = np.random.default_rng(seed); d = REAL.iloc[r.integers(0, len(REAL), int(len(REAL) * 10 / NF))].reset_index(drop=True); u = d.condition.unique(); k = .21 / sd ** 2 - 1
    lw = np.log(d.words); q = d.condition.map(dict(zip(u, r.beta(.3 * k, .7 * k, len(u))))) + gap * (d.sex == 'female') + .08 * (lw - lw.mean()) + .05 * (d.site == 'other'); d['excluded'] = (r.random(len(d)) < q.clip(0, 1)).astype(int); o = {}
    for m in MIN: t = B4.test(d, m, B=599, seed=seed); o[m] = (t['p'] <= .05, t['p'] <= .0125, t['low'] <= 100 * gap <= t['high'], t['estimate'], t['clusters'])
    return o
if __name__ == '__main__':
    n = int(sys.argv[1])
    with Pool(4) as p:
        for sd in (.1, .2):
            for gap in (0, .2):
                R = p.map(one, [(s, gap, sd) for s in range(n)], chunksize=20); print(f'SD {100*sd:.0f}, difference {100*gap:.0f}:', '; '.join('min {}: p<=.05 {:.3f}, p<=.0125 {:.3f}, interval {:.3f}, mean estimate {:.1f}, conditions {:.0f}'.format(m, *[np.mean([x[m][j] for x in R]) for j in range(5)]) for m in MIN), flush=True)
