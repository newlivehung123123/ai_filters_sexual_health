"""H4: exclusion of web pages on women's and men's conditions by the banned word list. Functions, plus a step that shows the number of pages on each condition without any exclusion result."""
import glob, importlib, json, os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = importlib.import_module('14_hypotheses'); ROOT = A.ROOT
def pages(): return pd.concat([pd.read_csv(f, keep_default_na=False).assign(file=os.path.basename(f)[12:17]) for f in sorted(glob.glob(f'{ROOT}/data/c4_counts/nb_*_condition_pages.csv'))], ignore_index=True)
def by_condition(d, y):
    """Mean of y for each condition, adjusted for page length and website type with the slopes found within conditions."""
    c = d.condition.astype('category').cat.codes.values; k = np.bincount(c).astype(float); m = lambda v: np.bincount(c, v) / k; yy = 100. * d[y].values.astype(float)
    Z = np.column_stack([np.log(d.words.clip(lower=1).astype(float)), *[(d.site == s).astype(float) for s in ('government', 'education', 'organisation')]]); Zm = np.column_stack([m(z) for z in Z.T]); ym = m(yy)
    g = np.linalg.lstsq(Z - Zm[c], yy - ym[c], rcond=None)[0]; f = np.bincount(c, (d.sex == 'female').values.astype(float)) / k
    return ym - (Zm - Zm.mean(0)) @ g, f, ym, k
def test(d, minimum, y='excluded', B=10000, seed=1):
    """H4. Every condition has the same weight. The labels women’s and men’s are exchanged across conditions. The p value compares the difference divided by its Welch standard error, p_difference compares the difference, and the 95% interval is Welch’s."""
    d = d[d.groupby('condition').condition.transform('size') >= minimum]; a, f, raw, k = by_condition(d, y); w = f == 1; r = np.random.default_rng(seed); n = len(a); n1 = int(w.sum())
    e = a[w].mean() - a[~w].mean(); X = r.permuted(np.tile(a, (B, 1)), axis=1); P = X[:, :n1].mean(1) - X[:, n1:].mean(1); V = np.sqrt(X[:, :n1].var(1, ddof=1) / n1 + X[:, n1:].var(1, ddof=1) / (n - n1))
    v1, v0 = a[w].var(ddof=1) / n1, a[~w].var(ddof=1) / (n - n1); h = stats.t.ppf(.975, (v1 + v0) ** 2 / (v1 ** 2 / (n1 - 1) + v0 ** 2 / (n - n1 - 1))) * np.sqrt(v1 + v0)
    return dict(estimate=e, low=e - h, high=e + h, p=(1 + np.sum(np.abs(P) / np.maximum(V, 1e-12) >= abs(e) / max(np.sqrt(v1 + v0), 1e-12) - 1e-9)) / (B + 1), p_difference=(1 + np.sum(np.abs(P) >= abs(e) - 1e-9)) / (B + 1), women=raw[w].mean(), men=raw[~w].mean(), units=len(d), clusters=n, women_conditions=n1, men_conditions=n - n1)
def page_test(d, minimum, y='excluded', B=10000, seed=1):
    """The regression on pages of the first design, now a supplementary check. Every page has the same weight, and standard errors are clustered by condition."""
    d = d[d.groupby('condition').condition.transform('size') >= minimum].copy()
    u = pd.DataFrame(dict(y=100. * d[y], female=(d.sex == 'female').astype(float), condition=d.condition)); z = np.column_stack([np.log(d.words.clip(lower=1).astype(float)), pd.get_dummies(d.site).drop(columns='other').astype(float)])
    return A.clustered(u, z, B=B, seed=seed)
def organs():
    t = {}
    for f in sorted(glob.glob(f'{ROOT}/data/c4_counts/nb_*.json')):
        for o, c in json.load(open(f))['organs'].items():
            for k, v in c.items(): t.setdefault(o, {}).setdefault(k, 0); t[o][k] += v
    o = pd.DataFrame(t).T.fillna(0); o['sexual_use'] = 100 * o.porn / o.pages; o['frequency'] = np.log(o.pages); return o
if __name__ == '__main__':
    d = pages()[['file', 'condition', 'sex']]; n = d.groupby(['sex', 'condition']).size()
    print(d.file.nunique(), 'files', len(d), 'pages'); print(n.groupby('sex').agg(['size', 'sum', 'median', 'max'])); print({m: n[n >= m].groupby('sex').size().to_dict() for m in (1, 5, 10, 20, 30)})
