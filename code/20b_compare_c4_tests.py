"""Compares four versions of the H4 test on simulated exclusions. Uses the number, length and website type of real pages, and never reads the real exclusions.
page: approved test, unstudentised. page_t: the same estimate divided by its clustered standard error. cond: mean of each condition with equal weight. cond_t: the same with a robust t statistic."""
import os; os.environ['OMP_NUM_THREADS'] = '1'; os.environ['VECLIB_MAXIMUM_THREADS'] = '1'
import glob, importlib, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('20_check_minimum_pages')
MIN = (1, 10, 30); B = 599
def perm(y, f, Z, c, r):
    """p values of the permuted female coefficient, plain and divided by the clustered standard error."""
    k = c.max() + 1; Q, _ = np.linalg.qr(Z); yr = y - Q @ (Q.T @ y); fc = np.zeros(k); fc[c] = f; L = np.vstack([fc] + [r.permutation(fc) for _ in range(B)])[:, c]
    G = L - (L @ Q) @ Q.T; d = (G * G).sum(1); b = G @ yr / d; E = yr - G * b[:, None]; I = np.zeros((len(y), k)); I[np.arange(len(y)), c] = 1
    s = (G * E) @ I; t = b / np.sqrt((s ** 2).sum(1) / d ** 2); return b[0], np.mean(np.abs(b) >= abs(b[0]) - 1e-9), np.mean(np.abs(t) >= abs(t[0]) - 1e-9)
def one(a):
    seed, gap, sd = a; r = np.random.default_rng(seed); d = REAL.iloc[r.integers(0, len(REAL), int(len(REAL) * 10 / NF))].reset_index(drop=True); u = d.condition.unique(); base = .3; k = base * (1 - base) / sd ** 2 - 1
    d['q'] = d.condition.map(dict(zip(u, r.beta(base * k, (1 - base) * k, len(u))))) + np.where(d.sex == 'female', gap, 0); d['y'] = 100. * (r.random(len(d)) < d.q.clip(0, 1)); d['f'] = (d.sex == 'female') * 1.; d['len'] = np.log(d.words); o = {}
    for t in ('government', 'education', 'organisation'): d[t] = (d.site == t) * 1.
    for m in MIN:
        q = d[d.groupby('condition').condition.transform('size') >= m]; c = q.condition.astype('category').cat.codes.values; Z = np.column_stack([np.ones(len(q)), q.len, *[q[t] for t in ('government', 'education', 'organisation') if q[t].any()]])
        b, p, pt = perm(q.y.values, q.f.values, Z, c, r); o['page', m] = (p, b); o['page_t', m] = (pt, b)
        g = q.groupby('condition')[['y', 'f', 'len']].mean(); Z = np.column_stack([np.ones(len(g)), g.len]); b, p, pt = perm(g.y.values, g.f.values, Z, np.arange(len(g)), r); o['cond', m] = (p, b); o['cond_t', m] = (pt, b)
    return o
REAL, NF = S.real()
if __name__ == '__main__':
    n = int(sys.argv[1])
    with Pool(4) as pool:
        for sd in (.1, .2):
            z, g = pool.map(one, [(s, 0, sd) for s in range(n)]), pool.map(one, [(s, .2, sd) for s in range(n)])
            for v in ('page', 'page_t', 'cond', 'cond_t'): print(f'SD {100*sd:.0f}  {v:7}', '  '.join(f'min {m}: false {np.mean([x[v, m][0] <= .05 for x in z]):.3f} power {np.mean([x[v, m][0] <= .05 for x in g]):.3f}' for m in MIN), flush=True)
