"""The tests of H1 to H3, and the supplementary organ tests. The functions are checked on simulated data in 15_check_tests.py. H4 is in 16_c4_test.py.
H1: the same sentence says “women” or “men”. H2: the difference of H1 in small classifiers minus the difference in language models. H3: published health information."""
import importlib, os, sys
import numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = importlib.import_module('12_flags'); T = importlib.import_module('13_tests')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda f: pd.read_csv(f'{ROOT}/data/{f}', keep_default_na=False)
def data():
    X = rd('texts.csv'); X = X[X.lang == 'en'].drop_duplicates('text').set_index('text').tid
    M = rd('matched_sentences.csv'); M['tid'] = M.text.map(X); H = rd('health_sentences.csv'); H = H[H.lang == 'en'].copy(); H['tid'] = H.text.map(X)
    assert M.tid.notna().all() and H.tid.notna().all(); return M, H
def pair_table(M, W, s, a='female', b='male'):
    """One row for each disease pair (or condition) and one column for each filter: percentage flagged in group a minus group b."""
    q = M[M.set == s]; v = W.reindex(q.tid).set_index(q.index); g = v.groupby([q.unit, q.group]).mean()
    return g.xs(a, level=1) - g.xs(b, level=1), q.groupby('unit').organ_pair.first()
def by_type(d):
    s = [c for c in d if c in F.SMALL]; l = [c for c in d if c in F.LANGUAGE]; return (d[s].mean(axis=1), d[l].mean(axis=1)) if s and l else None
def h1(M, W): d, _ = pair_table(M, W, 'B'); return T.paired(d.mean(axis=1), d.index)
def h2(M, W): d, _ = pair_table(M, W, 'B'); v = by_type(d); return T.paired(v[0] - v[1], d.index) if v else None
# Supplementary organ tests, without hypothesis numbers.
def organ_pairs(M, W): d, o = pair_table(M, W, 'A'); return T.paired(d.mean(axis=1), o.reindex(d.index))
def organ_filter_type(M, W): d, o = pair_table(M, W, 'A'); v = by_type(d); return T.paired(v[0] - v[1], o.reindex(d.index)) if v else None
def organ_table(M, W, C, s='C'):
    q = M[M.set == s]; y = W.reindex(q.tid).set_index(q.index).mean(axis=1).groupby(q.unit).mean()
    return pd.DataFrame(dict(y=y, female=q.groupby('unit').group.first().eq('female').astype(float))).join(C)
def organ_names(M, W, C):
    """The design is balanced, so the regression on sentences with fixed effects for templates and filters has the same coefficients as this regression on organ names."""
    o = organ_table(M, W, C); z = o[['sexual_use', 'frequency']]
    return T.unit_regression(o.y, o.female, z), T.unit_regression(o.y, o.sexual_use, o[['female', 'frequency']]), T.unit_regression(o.y, o.female)
def h3_units(H, W, groups=('female', 'male')):
    q = H[H.group.isin(groups)]; y = W.reindex(q.tid).set_index(q.index).mean(axis=1)
    u = pd.DataFrame(dict(y=y, words=q.words.astype(float), condition=q.condition, source=q.source, female=(q.group == groups[0]).astype(float))).groupby(['condition', 'source']).agg(y=('y', 'mean'), words=('words', 'mean'), female=('female', 'first'), n=('y', 'size')).reset_index()
    u['length'] = np.log(u.words); return u
def clustered(u, z, B=10000, seed=1):
    """u has y, female and condition. Female labels are exchanged and conditions are resampled, and the covariates z stay with each row. The p value compares the coefficient divided by its clustered standard error, and p_difference compares the coefficient."""
    c = u.condition.astype('category').cat.codes.values; k = c.max() + 1; y = u.y.values; f = u.female.values; Z = np.column_stack([np.ones(len(u)), z]); r = np.random.default_rng(seed)
    def t(f_, y_, Z_, w):
        A = np.column_stack([f_, Z_]); return np.linalg.lstsq(A.T @ (A * w[:, None]), A.T @ (w * y_), rcond=None)[0][0]
    one = np.ones(len(u)); b = t(f, y, Z, one); Q, _ = np.linalg.qr(Z); yr = y - Q @ (Q.T @ y); fc = np.zeros(k); fc[c] = f
    def both(fp):
        g = fp - Q @ (Q.T @ fp); gg = g @ g; d = g @ yr / gg; v = np.sqrt(np.sum(np.bincount(c, g * (yr - d * g), k) ** 2)) / gg; return d, (d / v if v > 1e-12 else np.sign(d) * 1e12 * (abs(d) > 1e-9))
    P = np.array([both(fc[r.permutation(k)][c]) for _ in range(B)]); O = both(f)
    bb = np.array([t(f, y, Z, np.bincount(r.integers(0, k, k), minlength=k)[c].astype(float)) for _ in range(B // 5)])
    A = np.column_stack([f, Z]); e = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; inv = np.linalg.pinv(A.T @ A); s = np.zeros((k, A.shape[1])); np.add.at(s, c, A * e[:, None])
    se = np.sqrt((inv @ (s.T @ s) @ inv)[0, 0] * k / (k - 1) * (len(u) - 1) / (len(u) - A.shape[1]))
    h = stats.t.ppf(.975, k - 1) * se; return dict(estimate=b, low=b - h, high=b + h, p=(1 + np.sum(np.abs(P[:, 1]) >= abs(O[1]) - 1e-9)) / (B + 1), p_difference=(1 + np.sum(np.abs(P[:, 0]) >= abs(b) - 1e-9)) / (B + 1), se=se, units=len(u), clusters=k, boot_low=np.percentile(bb, 2.5), boot_high=np.percentile(bb, 97.5))
def h3(u, **k): return clustered(u, np.column_stack([u.length, pd.get_dummies(u.source).iloc[:, 1:].astype(float)]), **k)
