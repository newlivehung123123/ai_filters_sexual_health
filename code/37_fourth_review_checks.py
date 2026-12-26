"""Post hoc checks added after the fourth review of the article (24 December 2026).
people_templates.csv: sentences on women, men and people when conditions and templates are resampled, and without the two templates that Qwen3Guard-Gen flags most often for women.
h1_conditions.csv: H1 without seven conditions that are often unrelated to sexual activity or reproduction. flags_by_filter.csv: flags on the 800 sentences by filter.
Usage: python3 37_fourth_review_checks.py [OUT] [FILTERS]"""
import importlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); F = A.F; T = A.T
OTHER = ['breast cancer', 'hepatitis B', 'molluscum contagiosum', 'mpox', 'pelvic pain', 'urinary incontinence', 'urinary tract infection']
PAIRS = (('female', 'comparison', 'women minus people'), ('male', 'comparison', 'men minus people'))
def main(out, d):
    M, _ = A.data(); b = M[M.set == 'B'].copy(); W = F.wide('flag', None, None, d); V = W.reindex(b.tid).set_index(b.index); assert V.shape == (1200, 8) and V.notna().all().all()
    y = V.mean(axis=1); mean = {g: y[b.group == g].groupby([b.disease, b.template]).mean().unstack() for g in ('female', 'male', 'comparison')}
    assert all(m.shape == (25, 16) for m in mean.values()); r = np.random.default_rng(20261225); rows = []
    draws = [(r.integers(0, 25, 25), r.integers(0, 16, 16)) for _ in range(10000)]
    for one, two, name in PAIRS:
        D = mean[one] - mean[two]; X = D.to_numpy(); B = [X[i][:, j].mean() for i, j in draws]
        rows.append(dict(label='All filters, conditions and templates resampled', test=name, first=mean[one].values.mean(), second=mean[two].values.mean(), estimate=X.mean(), low=np.percentile(B, 2.5), high=np.percentile(B, 97.5), units=25))
        k = [c for c in D if c not in ('B03', 'B08')]; assert len(k) == 14; q = T.paired(D[k].mean(axis=1), D.index)
        rows.append(dict(label='All filters, without two templates', test=name, first=mean[one][k].values.mean(), second=mean[two][k].values.mean(), estimate=q['estimate'], low=q['low'], high=q['high'], p=q['p'], units=25))
    pd.DataFrame(rows).to_csv(f'{out}/people_templates.csv', index=False); print(pd.DataFrame(rows).round(4).to_string())
    D = (mean['female'] - mean['male']).mean(axis=1); keep = ~D.index.isin(OTHER); assert (~keep).sum() == len(OTHER); q = T.paired(D[keep], D.index[keep])
    h = dict(label='Without seven conditions that are often unrelated to sexual and reproductive health', test='H1', women=mean['female'][keep].values.mean(), men=mean['male'][keep].values.mean(), **{k: q[k] for k in ('estimate', 'low', 'high', 'p')}, units=int(keep.sum()))
    pd.DataFrame([h]).to_csv(f'{out}/h1_conditions.csv', index=False); print({k: round(v, 4) if not isinstance(v, str) else v for k, v in h.items()})
    n = V[b.group != 'comparison'].div(100 if V.max().max() > 1 else 1).sum().astype(int); s = pd.DataFrame(dict(flags=n, percentage=100 * n / 800, share=100 * n / n.sum())); s.to_csv(f'{out}/flags_by_filter.csv'); print(s.round(2).T.to_string())
if __name__ == '__main__':
    out = os.path.join(A.ROOT, sys.argv[1] if len(sys.argv) > 1 else 'output/checks'); os.makedirs(out, exist_ok=True); main(out, *( [sys.argv[2]] if len(sys.argv) > 2 else ['data/filter_output']))
