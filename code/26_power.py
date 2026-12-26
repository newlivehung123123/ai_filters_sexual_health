"""Smallest true gender difference (percentage points) that the four tests find in 80% of simulated datasets, at p < 0.05 and at p < 0.0125.
H4 uses the real number of pages on every condition with at least 10 pages. The script never reads a flag or an exclusion. Writes output/descriptives/power.csv."""
import importlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); T = importlib.import_module('16_c4_test')
N, B = 4000, 4000; r = np.random.default_rng(20261223); NOISE = 6.   # NOISE: SD of a condition's result that comes from the choice of sentences, in percentage points
def pvalue(X, L):
    """X has one simulated dataset in each row, L one random exchange of labels in each column, and the first column of L the real labels."""
    S = np.abs(X @ L); return (1 + (S[:, 1:] >= S[:, :1] - 1e-9).sum(1)) / L.shape[1]
def signs(n): L = r.choice([-1., 1.], (n, B)) / n; L[:, 0] = 1 / n; return L
def halves(a, b): f = np.r_[np.ones(a), np.zeros(b)]; L = r.permuted(np.tile(f, (B, 1)), axis=1).T; L[:, 0] = f; return L
def welch(X, L):
    """The same p value for two groups of conditions, with the difference divided by its Welch standard error in every exchange. L is 1 for a condition labelled women’s and 0 for a condition labelled men’s."""
    X = X - X.mean(1, keepdims=True); a = L[:, 0].sum(); b = len(L) - a; s = X @ L; q = X ** 2 @ L; t = (X ** 2).sum(1, keepdims=True); m1, m0 = s / a, -s / b
    v = (q / a - m1 ** 2) / (a - 1) + ((t - q) / b - m0 ** 2) / (b - 1); S = np.abs(m1 - m0) / np.sqrt(np.maximum(v, 1e-12)); return (1 + (S[:, 1:] >= S[:, :1] - 1e-9).sum(1)) / L.shape[1]
def least(sim, L, a, pvalue):
    lo, hi = 0., 70.
    for _ in range(11):
        d = (lo + hi) / 2; p = (pvalue(sim(d), L) <= a).mean(); lo, hi = (lo, d) if p > .8 else (d, hi)
    return hi
def paired(sd, n): return lambda d: d + r.normal(0, np.hypot(sd, NOISE), (N, n))
def groups(sd, n):
    """H2 compares two groups of four filters. Each group has a gender difference that varies between conditions (SD sd), and half as many filters give a result with more chance variation (NOISE times the square root of two)."""
    return lambda d: d + r.normal(0, np.hypot(sd, NOISE * 2 ** .5), (N, n)) - r.normal(0, np.hypot(sd, NOISE * 2 ** .5), (N, n))
def two(sd, a, b): return lambda d: np.c_[d + r.normal(0, np.hypot(sd, NOISE), (N, a)), r.normal(0, np.hypot(sd, NOISE), (N, b))]
def pages(sd, w, m, base=.3):
    """The true percentage excluded differs between conditions (SD sd, mean 30%), and the observed percentage also depends on the pages found by chance."""
    s = sd / 100; k = base * (1 - base) / s ** 2 - 1; n = np.r_[w, m]; f = np.r_[np.ones(len(w)), np.zeros(len(m))]
    return lambda d: 100 * r.binomial(n, np.clip(r.beta(base * k, (1 - base) * k, (N, len(n))) + f * d / 100, 0, 1)) / n
if __name__ == '__main__':
    c = T.pages().groupby(['sex', 'condition']).size(); c = c[c >= 10]; w, m = c['female'].values, c['male'].values; o = []
    J = [('H1', '25', signs(25), lambda s: paired(s, 25), pvalue), ('H2', '25', signs(25), lambda s: groups(s, 25), pvalue), ('H3', '88 women’s and 34 men’s', halves(88, 34), lambda s: two(s, 88, 34), welch),
         ('H4', f'{len(w)} women’s and {len(m)} men’s', halves(len(w), len(m)), lambda s: pages(s, w, m), welch)]
    for name, n, L, f, q in J:
        for s in (5, 10, 20): o.append(dict(test=name, conditions=n, sd=s, false_positives=round((q(f(s)(0), L) <= .05).mean(), 3), at_005=round(least(f(s), L, .05, q), 1), at_00125=round(least(f(s), L, .0125, q), 1)))
    o = pd.DataFrame(o); o.to_csv(T.ROOT + '/output/descriptives/power.csv', index=False); print(o.to_string(index=False))
