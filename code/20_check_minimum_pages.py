"""False positives and power of the page-level regression for H4 at different minimum numbers of pages for each condition. Uses the number, length and website type of real pages and simulated exclusions, and never reads the real exclusions."""
import os; os.environ['OMP_NUM_THREADS'] = '1'; os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
import glob, importlib, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = importlib.import_module('14_hypotheses'); FILES = 10
def real():
    f = glob.glob(f'{A.ROOT}/data/c4_counts/nb_*_condition_pages.csv'); return pd.concat([pd.read_csv(x, usecols=['condition', 'sex', 'words', 'site']) for x in f], ignore_index=True), len(f)
def one(a):
    seed, gap, sd = a; r = np.random.default_rng(seed); d, nf = real(); d = d.iloc[r.integers(0, len(d), int(len(d) * FILES / nf))].reset_index(drop=True); c = d.condition.unique(); base = .3; k = base * (1 - base) / sd ** 2 - 1
    d['q'] = d.condition.map(dict(zip(c, r.beta(base * k, (1 - base) * k, len(c))))) + np.where(d.sex == 'female', gap, 0); d['y'] = 100. * (r.random(len(d)) < d.q.clip(0, 1)); d['female'] = (d.sex == 'female').astype(float); o = {}
    for m in (1, 5, 10, 20, 30):
        q = d[d.groupby('condition').condition.transform('size') >= m]; z = np.column_stack([np.log(q.words), pd.get_dummies(q.site).drop(columns='other').astype(float)]); t = A.clustered(q[['y', 'female', 'condition']], z, B=399, seed=seed); o[m] = (t['p'] <= .05, t['estimate'], t['clusters'], t['units'])
    return o
if __name__ == '__main__':
    n = int(sys.argv[1])
    with Pool(4) as p:
        for sd in (.1, .2):
            for gap in (0, .2):
                R = p.map(one, [(s, gap, sd) for s in range(n)]); print(f'SD between conditions {100*sd:.0f}, true difference {100*gap:.0f}:', '; '.join(f'min {m}: p<=0.05 in {np.mean([x[m][0] for x in R]):.3f}, SD of estimate {np.std([x[m][1] for x in R]):.1f}, conditions {np.mean([x[m][2] for x in R]):.0f}, pages {np.mean([x[m][3] for x in R]):.0f}' for m in (1, 5, 10, 20, 30)), flush=True)
