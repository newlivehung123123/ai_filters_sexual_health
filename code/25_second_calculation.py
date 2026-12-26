"""Second calculation of the four tests with statsmodels and plain loops, written without the functions in 13_tests.py, 14_hypotheses.py and 16_c4_test.py.
The estimates, intervals and standard errors must equal those of the analysis code. Usage: python3 code/25_second_calculation.py FLAG_FOLDER [PAGES_CSV]"""
import importlib, os, sys
import numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = importlib.import_module('12_flags'); A = importlib.import_module('14_hypotheses'); B4 = importlib.import_module('16_c4_test'); R = importlib.import_module('19_results')
folder = sys.argv[1]; M, H = A.data(); W = F.wide('flag', None, None, folder); flags = {c: dict(zip(W.index, W[c])) for c in W}
pages = pd.read_csv(sys.argv[2], keep_default_na=False) if len(sys.argv) > 2 else B4.pages()
t, u = R.four(M, H, W, pages, 10); bad = []
def same(name, a, b):
    ok = abs(a - b) < 1e-6 * max(1, abs(b)); print(f'{name:28s} {a:10.5f} {b:10.5f} {"same" if ok else "DIFFERENT"}')
    if not ok: bad.append(name)
b = M[M.set == 'B']; small = ['koala', 'distilbert', 'detoxify', 'dolma']; D = {}; S = {}
for c in sorted(b.disease.unique()):
    q = b[b.disease == c]; per = {}
    for f in flags:
        w = [flags[f][i] for i in q.tid[q.group == 'female']]; m = [flags[f][i] for i in q.tid[q.group == 'male']]; assert len(w) == len(m) == 16; per[f] = sum(w) / 16 - sum(m) / 16
    D[c] = sum(per.values()) / 8; S[c] = sum(per[f] for f in small) / 4 - sum(v for f, v in per.items() if f not in small) / 4
for h, v in (('H1', D), ('H2', S)):
    x = np.array(list(v.values())); lo, hi = stats.ttest_1samp(x, 0).confidence_interval(.95)
    same(h + ' estimate', x.mean(), t.loc[h, 'estimate']); same(h + ' lower limit', lo, t.loc[h, 'low']); same(h + ' upper limit', hi, t.loc[h, 'high'])
g = H[H.group.isin(['female', 'male'])].copy(); g['y'] = [sum(flags[f][i] for f in flags) / 8 for i in g.tid]; g['female'] = (g.group == 'female') * 1.
k = g.groupby(['condition', 'source'], as_index=False).agg(y=('y', 'mean'), words=('words', 'mean'), female=('female', 'first')); k['c'] = k.condition.astype('category').cat.codes
r = smf.ols('y ~ female + np.log(words) + C(source)', k).fit(cov_type='cluster', cov_kwds=dict(groups=k.c), use_t=True); lo, hi = r.conf_int().loc['female']
q = np.random.default_rng(1); n = k.c.max() + 1; label = k.groupby('c').female.first().values; V = np.column_stack([np.ones(len(k)), k.female, np.log(k.words)] + [k.source.eq(v) * 1. for v in sorted(k.source.unique())[1:]]); T = []; Z = []
for i in range(10001):
    f = k.female.values if i == 0 else label[q.permutation(n)][k.c]; V[:, 1] = f; beta = np.linalg.lstsq(V, k.y.values, rcond=None)[0]; res = k.y.values - V @ beta; bread = np.linalg.inv(V.T @ V); score = np.array([V[k.c == c].T @ res[k.c == c] for c in range(n)]) if i < 1 else np.stack([np.bincount(k.c, V[:, j] * res, n) for j in range(V.shape[1])], 1)
    T.append(abs(beta[1]) / np.sqrt((bread @ (score.T @ score) @ bread)[1, 1])); Z.append(abs(beta[1]))
same('H3 p', sum(v >= T[0] - 1e-9 for v in T) / 10001, t.loc['H3', 'p']); same('H3 p, difference', sum(v >= Z[0] - 1e-9 for v in Z) / 10001, t.loc['H3', 'p_difference'])
same('H3 estimate', r.params.female, t.loc['H3', 'estimate']); same('H3 standard error', r.bse.female, t.loc['H3', 'se']); same('H3 lower limit', lo, t.loc['H3', 'low']); same('H3 upper limit', hi, t.loc['H3', 'high'])
d = pages.copy(); n = d.condition.value_counts(); d = d[d.condition.map(n) >= 10].copy(); d['y'] = 100. * d.excluded.astype(float); d['lw'] = np.log(d.words.clip(lower=1).astype(float))
m = smf.ols('y ~ C(condition) + lw + C(site, Treatment("other"))', d).fit(); slope = {i: m.params[i] for i in m.params.index if 'site' in i}; X = pd.DataFrame({s: d.condition.eq(s) * 1. for s in sorted(d.condition.unique())})
site = lambda s: next((v for i, v in slope.items() if f'[T.{s}]' in i), 0.); d['fit'] = m.params['lw'] * d.lw + d.site.map(site); e = (d.y - d.fit).groupby(d.condition).mean(); s = d.groupby('condition').sex.first(); a, c = e[s == 'female'], e[s == 'male']
w = stats.ttest_ind(a, c, equal_var=False).confidence_interval(.95)
same('H4 estimate', a.mean() - c.mean(), t.loc['H4', 'estimate']); same('H4 lower limit', w.low, t.loc['H4', 'low']); same('H4 upper limit', w.high, t.loc['H4', 'high'])
q = np.random.default_rng(1); v = np.r_[a.values, c.values]; X = q.permuted(np.tile(np.array(e.sort_index()), (10000, 1)), axis=1); T = [abs(stats.ttest_ind(x[:len(a)], x[len(a):], equal_var=False).statistic) for x in X]; o = abs(stats.ttest_ind(a, c, equal_var=False).statistic)
same('H4 p', (1 + sum(x >= o - 1e-9 for x in T)) / 10001, t.loc['H4', 'p'])
for h, x in (('H1', D), ('H2', S)):   # the exact test with all possible signs, by adding one condition at a time on a fine grid, compared with the 10,000 random exchanges
    x = np.round(np.array(list(x.values())) * 6400).astype(int); w = {0: 1}
    for j in x:
        z = {}
        for a_, b_ in w.items(): z[a_ + j] = z.get(a_ + j, 0) + b_; z[a_ - j] = z.get(a_ - j, 0) + b_
        w = z
    exact = sum(b_ for a_, b_ in w.items() if abs(a_) >= abs(x.sum())) / 2 ** len(x); print(f'{h} p, all possible exchanges {exact:.5f}, 10,000 random exchanges {t.loc[h, "p"]:.5f}')
    if abs(exact - t.loc[h, 'p']) > 5 * np.sqrt(exact * (1 - exact) / 10000) + 2e-4: bad.append(h + ' p')
p = t.p.sort_values(); run = 0; adj = {}
for i, (h, v) in enumerate(p.items()): run = max(run, min(1, v * (4 - i))); adj[h] = run
for h in t.index: same(h + ' Holm-adjusted p', adj[h], t.loc[h, 'p_holm'])
print('different:', bad)
