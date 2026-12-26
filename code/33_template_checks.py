"""Post hoc checks of single templates in the matched sentences (added after the first independent review of the article, 24 December 2026).
templates.csv: percentage of sentences flagged for women and men by template and filter. templates_left_out.csv: H1, H2 and every filter without one template.
templates_bootstrap.csv: 95% intervals when conditions and templates are resampled. Usage: python3 33_template_checks.py [OUT] [FILTERS]"""
import importlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); F = A.F; T = A.T
def tests(b, W):
    d, _ = A.pair_table(b, W, 'B'); s = [c for c in d if c in F.SMALL]; l = [c for c in d if c in F.LANGUAGE]; o = {'All filters (H1)': d.mean(axis=1), 'H2': d[s].mean(axis=1) - d[l].mean(axis=1)}
    o.update({c: d[c] for c in d}); return {k: T.paired(v, v.index) for k, v in o.items()}
def main(out, d):
    M, _ = A.data(); b = M[M.set == 'B'].copy(); W = F.wide('flag', None, None, d); V = W.reindex(b.tid).set_index(b.index)
    t = V.groupby([b.template, b.group]).mean(); t['All filters'] = V.mean(axis=1).groupby([b.template, b.group]).mean(); t.reset_index().to_csv(f'{out}/templates.csv', index=False)
    rows = []; names = sorted(b.template.unique()); assert len(names) == 16
    for label, drop in [('All 16 templates', [])] + [('Without ' + x, [x]) for x in names] + [('Without B03 and B08', ['B03', 'B08'])]:
        for k, r in tests(b[~b.template.isin(drop)], W).items(): rows.append(dict(label=label, test=k, **{x: r[x] for x in ('estimate', 'low', 'high', 'p')}))
    pd.DataFrame(rows).to_csv(f'{out}/templates_left_out.csv', index=False)
    r = np.random.default_rng(20261224); w, m = [V[b.group == g].groupby([b.disease, b.template]).mean() for g in ('female', 'male')]; D = w - m; assert len(D) == 400; X = D.values.reshape(25, 16, -1); B = []
    sm = [i for i, c in enumerate(D) if c in F.SMALL]; la = [i for i, c in enumerate(D) if c in F.LANGUAGE]
    for _ in range(10000): x = X[r.integers(0, 25, 25)][:, r.integers(0, 16, 16)].mean(axis=(0, 1)); B.append(np.r_[x.mean(), x[sm].mean() - x[la].mean(), x])
    B = np.array(B); x = X.mean(axis=(0, 1)); e = np.r_[x.mean(), x[sm].mean() - x[la].mean(), x]
    pd.DataFrame(dict(test=['All filters (H1)', 'H2'] + list(D), estimate=e, low=np.percentile(B, 2.5, axis=0), high=np.percentile(B, 97.5, axis=0))).to_csv(f'{out}/templates_bootstrap.csv', index=False)
if __name__ == '__main__':
    out = os.path.join(A.ROOT, sys.argv[1] if len(sys.argv) > 1 else 'output/checks'); os.makedirs(out, exist_ok=True); main(out, sys.argv[2] if len(sys.argv) > 2 else 'data/filter_output')
