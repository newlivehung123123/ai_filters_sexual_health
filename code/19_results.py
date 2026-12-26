"""The four hypothesis tests, and the regressions on organ names for the supplement. Run after all filters and C4 files are finished: python3 19_results.py MINIMUM_PAGES"""
import importlib, json, os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); B4 = importlib.import_module('16_c4_test'); F, T = A.F, A.T
ORDER = ['H1', 'H2', 'H3', 'H4']
def four(M, H, W, pages, minimum):
    """One row for each hypothesis, in percentage points. women and men are unadjusted percentages."""
    r = lambda s, g: W.reindex(M[(M.set == s) & (M.group == g)].tid).mean().mean(); o = {}
    o['H1'] = dict(A.h1(M, W), women=r('B', 'female'), men=r('B', 'male')); d, _ = A.pair_table(M, W, 'B'); s, l = [v.mean() for v in A.by_type(d)]; o['H2'] = dict(A.h2(M, W), small=s, language=l)
    u = A.h3_units(H, W); o['H3'] = dict(A.h3(u), women=u.y[u.female == 1].mean(), men=u.y[u.female == 0].mean())
    if pages is not None: o['H4'] = B4.test(pages, minimum)
    t = pd.DataFrame(o).T.reindex([h for h in ORDER if h in o]); t['p'] = t.p.astype(float); t['p_holm'] = T.holm(t.p.values); return t, u
def organ_models(M, W, C):
    """Supplement: Female alone, Female with both covariates, and each covariate, with 26 organ names."""
    o = A.organ_table(M, W, C); z = lambda *k: o[list(k)] if k else None; rows = []
    for n, (cols) in enumerate((['female'], ['sexual_use'], ['female', 'sexual_use'], ['female', 'sexual_use', 'frequency']), 1):
        X = np.column_stack([np.ones(len(o))] + [o[c] for c in cols]); e = o.y - X @ np.linalg.lstsq(X, o.y, rcond=None)[0]; r2 = 1 - e @ e / ((o.y - o.y.mean()) @ (o.y - o.y.mean()))
        for c in cols: r = T.unit_regression(o.y, o[c], z(*[k for k in cols if k != c])); rows.append(dict(model=n, variable=c, **r, r2=r2))
    return pd.DataFrame(rows)
def run(d='data/filter_output', out='output', C=None, pages=None, minimum=None):
    out = os.path.join(A.ROOT, out); os.makedirs(out, exist_ok=True); M, H = A.data(); W = F.wide('flag', None, None, d); need = pd.concat([M[M.set == 'B'].tid, H[H.group.isin(['female', 'male'])].tid]).unique(); assert W.reindex(need).notna().all().all(), 'answers missing for the texts of H1 to H3'
    t, u = four(M, H, W, pages, minimum); t['filters'] = W.shape[1]
    t.to_csv(f'{out}/four_hypotheses.csv', index_label='hypothesis')
    if W.reindex(M.tid.unique()).notna().all().all(): organ_models(M, W, C).to_csv(f'{out}/organ_models.csv', index=False)
    else: print('The organ regressions wait for the other matched sentences. Run again when every filter has finished.')
    u.to_csv(f'{out}/units_h3.csv', index=False); return t
if __name__ == '__main__':
    minimum = int(sys.argv[1]); C = B4.organs(); C.to_csv(f'{A.ROOT}/data/organ_use.csv'); W = F.available(); assert len(W) == 8, f'only {W} are finished'
    print(run(C=C[['sexual_use', 'frequency']], pages=B4.pages(), minimum=minimum).round(4).to_string())
