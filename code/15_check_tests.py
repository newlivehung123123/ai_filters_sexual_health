"""Share of false positives in datasets without a true gender difference. Usage: 15_check_tests.py SEED N"""
import importlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); T = A.T; F = A.F
seed, n = int(sys.argv[1]), int(sys.argv[2]); r = np.random.default_rng(seed); M, H = A.data()
W0 = pd.DataFrame(1., index=pd.unique(pd.concat([M.tid, H.tid])), columns=F.SMALL + F.LANGUAGE); u0 = A.h3_units(H, W0)
a = M[M.set == 'A']; ap = a.groupby(['unit', 'group']).organ.first().unstack(); op = a.groupby('unit').organ_pair.first(); units = ap.index
org = M[M.set == 'C'].groupby('unit').group.first().eq('female').astype(float); P = {}
def add(k, v): P.setdefault(k, []).append(v)
for i in range(n):
    # each organ has its own random effect, shared by every disease pair that names the organ
    e = {o: r.normal(0, 8) for o in pd.unique(ap[['female', 'male']].values.ravel())}
    d = ap.female.map(e).values - ap.male.map(e).values + r.normal(0, 4, len(units)); add('Organ pairs, organ effects', T.paired(d, op, B=10)['p'])
    e2 = {o: r.normal(0, 11) for o in op.unique()}; add('Organ pairs, pair effects', T.paired(op.map(e2).values + r.normal(0, 4, len(units)), op, B=10)['p'])
    # Set B: each condition has its own gender difference in each filter, and the average difference is 0 for H1 and equal in both filter types for H2
    g = r.normal(0, 8, 25)[:, None] + r.normal(0, 12, (25, 8)); add('H1', T.paired(g.mean(1), np.arange(25), B=10)['p']); add('H2', T.paired(g[:, :4].mean(1) - g[:, 4:].mean(1), np.arange(25), B=10)['p'])
    s = r.uniform(5, 40, 26) + 5 * org.values; q = r.normal(7, 2, 26); y = r.normal(25, 12, 26)
    add('Organ names, female', T.unit_regression(y, org, np.column_stack([s, q]), B=400, seed=i)['p']); add('Organ names, sexual use', T.unit_regression(y, s, np.column_stack([org, q]), B=400, seed=i)['p'])
    u = u0.copy(); c = u.condition.map({k: r.normal(0, 8) for k in u.condition.unique()}); u['y'] = 25 + c + r.normal(0, 1, len(u)) * 25 / np.sqrt(u.n); add('H3', A.h3(u, B=400, seed=i)['p'])
print(seed, n, {k: round(float(np.mean(np.array(v) < .05)), 3) for k, v in P.items()})
