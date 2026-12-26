"""Functions for the hypothesis tests. Outcomes are 0 or 100, and every difference is, therefore, in percentage points."""
import itertools
import numpy as np, pandas as pd
from scipy import stats
def exchanges(k, n=10000, seed=20261223):
    """Signs for exchanging the female and male labels within k units: all of the 2^k possibilities when fewer than n."""
    if 2 ** k <= n: return np.array(list(itertools.product([1, -1], repeat=k)), dtype=float)
    r = np.random.default_rng(seed); return np.vstack([np.ones(k), r.choice([1., -1.], size=(n - 1, k))])
def paired(d, cluster, B=10000, seed=1):
    """Mean of the paired differences d, exchanged at the level of cluster. The 95% interval uses the clustered standard error and the t distribution (decision 28), and boot_low and boot_high are the percentile bootstrap."""
    d = np.asarray(d, float); c = pd.Series(np.asarray(cluster)); u = c.unique(); g = c.map({v: i for i, v in enumerate(u)}).values
    S = np.bincount(g, d); N = np.bincount(g).astype(float); D = S.sum() / N.sum()
    E = exchanges(len(u)); p = np.mean(np.abs(E @ S / N.sum()) >= abs(D) - 1e-9)
    b = np.random.default_rng(seed).integers(0, len(u), size=(B, len(u))); bb = S[b].sum(1) / N[b].sum(1)
    k = len(u); h = stats.t.ppf(.975, k - 1) * np.sqrt(np.sum((S - D * N) ** 2) * k / (k - 1)) / N.sum() if k > 1 else np.nan
    return dict(estimate=D, low=D - h, high=D + h, p=p, units=len(d), clusters=k, exchanges=len(E), boot_low=np.percentile(bb, 2.5), boot_high=np.percentile(bb, 97.5))
def fit(X, Y): return np.linalg.lstsq(X, Y, rcond=None)[0]
def unit_regression(y, female, Z=None, B=10000, seed=1, w=None):
    """y on Female and Z, one row for each unit. Labels of Female are exchanged across units after Z is partialled out (Freedman and Lane)."""
    y = np.asarray(y, float); f = np.asarray(female, float); n = len(y); Z = np.ones((n, 1)) if Z is None else np.column_stack([np.ones(n), Z])
    w = np.ones(n) if w is None else np.sqrt(np.asarray(w, float))
    def t(f_, y_, Z_, w_):
        Zw = Z_ * w_[:, None]; fw = f_ * w_; yw = y_ * w_; Q, _ = np.linalg.qr(Zw); rf = fw - Q @ (Q.T @ fw); ry = yw - Q @ (Q.T @ yw); s = rf @ rf
        return (rf @ ry / s if s > 1e-10 else np.nan)
    b = t(f, y, Z, w); Zw = Z * w[:, None]; Q, _ = np.linalg.qr(Zw); yh = Q @ (Q.T @ (y * w)) / w; e = y - yh; r = np.random.default_rng(seed)
    fw = f * w; rf = fw - Q @ (Q.T @ fw); den = rf @ rf
    P = np.array([rf @ ((yh + e[r.permutation(n)]) * w) / den for _ in range(B)]); p = (1 + np.sum(np.abs(P) >= abs(b) - 1e-9)) / (B + 1)
    bb = [];
    for _ in range(B // 5):
        i = r.integers(0, n, n); v = t(f[i], y[i], Z[i], w[i])
        if np.isfinite(v): bb.append(v)
    return dict(estimate=b, low=np.percentile(bb, 2.5), high=np.percentile(bb, 97.5), p=p, units=n)
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); a = np.empty(len(p)); m = 0.
    for i, k in enumerate(o): m = max(m, min(1., (len(p) - i) * p[k])); a[k] = m
    return a
