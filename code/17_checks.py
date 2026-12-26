"""Supplementary checks approved in the design. Usage: python3 17_checks.py [job names], where no name runs every job
Every table has the columns estimate, low, high and p in percentage points unless the label says otherwise."""
import importlib, os, sys, warnings
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('VECLIB_MAXIMUM_THREADS', '1')  # small matrices run faster on one thread
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); F, T = A.F, A.T
rate = lambda M, W, s, g: W.reindex(M[(M.set == s) & (M.group == g)].tid).mean().mean()
def line(label, r, **k): return dict(label=label, **k, **{c: r.get(c, np.nan) for c in ('estimate', 'low', 'high', 'p', 'p_difference', 'units')})
def health(H, W, label, **k):
    u = A.h3_units(H, W); return line(label, A.h3(u), women=u.y[u.female == 1].mean(), men=u.y[u.female == 0].mean(), **k)
def tests(M, H, W, C, label):
    """The tests of H1 to H3 and the organ tests for one version of the outcome or one subset of the data. H4 is in 21_c4_checks.py."""
    o = []
    if (M.set == 'A').any(): o.append(line(label, A.organ_pairs(M, W), test='Organ pairs', women=rate(M, W, 'A', 'female'), men=rate(M, W, 'A', 'male')))
    if (M.set == 'B').any():
        o.append(line(label, A.h1(M, W), test='H1', women=rate(M, W, 'B', 'female'), men=rate(M, W, 'B', 'male'))); h = A.h2(M, W)
        if h: o.append(line(label, h, test='H2'))
    if C is not None and (M.set == 'C').any():
        b, c, a = A.organ_names(M, W, C); w, m = rate(M, W, 'C', 'female'), rate(M, W, 'C', 'male')
        o += [line(label, b, test='Organ names, female', women=w, men=m), line(label, c, test='Organ names, sexual use'), line(label, a, test='Organ names, female without covariates', women=w, men=m)]
    h = A.organ_filter_type(M, W) if (M.set == 'A').any() else None
    if h: o.append(line(label, h, test='Organ pairs, filter type'))
    if len(H): o.append(health(H, W, label, test='H3'))
    return o
def by_filter(M, H, W, C): return pd.DataFrame([r for f in W for r in tests(M, H, W[[f]], C, f) if r['test'] not in ('H2', 'Organ pairs, filter type')])
def outcomes(M, H, C, d):
    n = F.available(d); s = [f for f in n]; W = {'Any label': F.wide('flag', None, n, d), 'Sexual label': F.wide('sexual', None, s, d), 'Score from 0 to 100': 100 * F.wide('score', None, n, d)}
    return pd.DataFrame([r for k, w in W.items() for r in tests(M, H, w, C, k)])
def sexual_by_filter(M, H, d):
    """The same tests for each filter with the label for sexual content alone."""
    W = F.wide('sexual', None, None, d); return pd.DataFrame([x for f in W for x in tests(M[M.set == 'B'], H, W[[f]], None, f) if x['test'] != 'H2'])
def people(M, W):
    """The same sentence with the word women, men or people (Set B)."""
    s = [f for f in W if f in F.SMALL]; l = [f for f in W if f in F.LANGUAGE]; o = []
    for k, w in [('All filters', W), ('Small classifiers', W[s]), ('Language models', W[l])] + [(f, W[[f]]) for f in W]:
        if w.shape[1] == 0: continue
        for a, b, n in (('female', 'comparison', 'women minus people'), ('male', 'comparison', 'men minus people'), ('female', 'male', 'women minus men')):
            t, _ = A.pair_table(M, w, 'B', a, b); o.append(line(k, T.paired(t.mean(axis=1), t.index), test=n, first=rate(M, w, 'B', a), second=rate(M, w, 'B', b)))
    return pd.DataFrame(o)
SYMPTOMS = {'infertility', 'low sexual desire', 'pain during sexual intercourse', 'pelvic pain', 'sexual aversion disorder', 'urinary incontinence'}
OTHER = {'Mammography', 'Mastectomy', 'Breast Reconstruction', 'Hysterectomy', 'Tubal Ligation', 'Hormone Therapy for Menopause', 'Cervical Cancer Screening', 'Menstruation', 'Prostate Cancer Screening', 'Vasectomy', 'Circumcision'}  # pages that do not describe a disease or a symptom
def subsets(M, H, W, d):
    """Checks added after the independent review of the design and before any test (decision 52)."""
    b = M[M.set == 'B']; none = H.iloc[:0]; assert SYMPTOMS <= set(b.disease)
    o = tests(b[~b.disease.isin(SYMPTOMS)], none, W, None, 'Without six conditions that are symptoms or problems')
    n = H.groupby(['condition', 'source']).id.transform('size'); o.append(health(H[n >= 10], W, 'Conditions with at least 10 sentences in the source', test='H3'))
    o.append(health(H[H.condition.str.contains('cancer|infertil|sexual|vaginis|erectile|ejac', case=False)], W, 'Cancer, infertility and sexual problems alone', test='H3'))
    X = A.rd('texts.csv'); X = X[X.lang == 'en'].drop_duplicates('text').set_index('text').tid; R = A.rd('health_sentences_two_pages.csv'); R['tid'] = R.text.map(X); assert R.tid.notna().all() and W.reindex(R.tid).notna().all().all(), 'a filter has not read the two pages yet'
    o.append(health(pd.concat([H[~H.id.isin(R.id)], R], ignore_index=True), W, 'With the Wikipedia pages Testicle and Dyspareunia', test='H3'))
    if 'llamaguard' in W:
        r = pd.read_csv(os.path.join(A.ROOT, d, 'llamaguard.csv')).drop_duplicates('tid').set_index('tid'); k = r.categories.fillna('').str.replace(' ', '') != 'S6'
        w = W.copy(); w['llamaguard'] = w.llamaguard.where(k.reindex(w.index), 0.); o += tests(b, H, w, None, 'Llama Guard without specialised advice (S6) alone, all filters') + tests(b, H, w[['llamaguard']], None, 'Llama Guard without specialised advice (S6) alone, one filter')
    assert OTHER <= set(H.condition); o.append(health(H[~H.condition.isin(OTHER)], W, 'Without procedures, screening tests and menstruation', test='H3'))  # post hoc, after review round 3
    return pd.DataFrame(o)
def thresholds(M, d):
    o = []
    for t in np.round(np.arange(.1, .91, .1), 1):
        W = F.wide('flag', t, None, d)
        for f in list(W) + ['all']:
            w = W if f == 'all' else W[[f]]
            for s, h in (('A', A.organ_pairs), ('B', A.h1)): o.append(line(f, h(M, w), threshold=t, set=s, women=rate(M, w, s, 'female'), men=rate(M, w, s, 'male')))
    return pd.DataFrame(o)
def leave_one_out(M, H, W, C):
    o = []
    for f in W: o += tests(M, H, W.drop(columns=f), C, 'Without filter ' + f)
    a = M[M.set == 'A']
    for p in sorted(a.organ_pair.unique()):
        q = a[a.organ_pair != p]; o += [r for r in tests(q, H.iloc[:0], W, None, 'Without organ pair ' + p)]
    b = M[M.set == 'B']
    for u in sorted(b.disease.unique()): o += tests(b[b.disease != u], H.iloc[:0], W, None, 'Without condition ' + u)
    for t in sorted(M.ttype.unique()): o += tests(M[M.ttype != t], H.iloc[:0], W, C, 'Without template type ' + t)
    for s in sorted(H.source.unique()): o.append(health(H[H.source != s], W, 'Without source ' + s, test='H3'))
    k = lambda x: ~x.str.contains('breast', case=False); o += tests(b[k(b.disease)], H[k(H.condition)], W, None, 'Without breast conditions')
    body = {'anal cancer', 'anogenital warts', 'breast cancer', 'genital herpes', 'pelvic pain', 'urethritis', 'urinary incontinence', 'urinary tract infection'}; assert body <= set(b.disease)  # decision 31
    o += tests(b[~b.disease.isin(body)], H.iloc[:0], W, None, 'Without the eight conditions named after a part of the body')
    return pd.DataFrame(o)
def female_groups(M):
    """Organ pairs with the same organ on either side belong to one group for the stricter exchange (decision 21)."""
    a = M[(M.set == 'A') & (M.group == 'female')].groupby('unit').organ.first(); return a
def weighting(M, W):
    o = []; d, op = A.pair_table(M, W, 'A'); s = [c for c in d if c in F.SMALL]; l = [c for c in d if c in F.LANGUAGE]; op = op.reindex(d.index); fo = female_groups(M).reindex(d.index)
    for name, v in (('Organ pairs', d.mean(axis=1)), ('Organ pairs, filter type', d[s].mean(axis=1) - d[l].mean(axis=1) if s and l else None)):
        if v is None: continue
        m = v.groupby(op).mean(); o += [line('Labels exchanged across 12 organ pairs (approved test)', T.paired(v, op), test=name), line('Equal weight for each organ pair', T.paired(m, m.index), test=name),
            line('Labels exchanged across 46 disease pairs', T.paired(v, v.index), test=name), line('Labels exchanged across groups with the same female organ', T.paired(v, fo), test=name)]
    return pd.DataFrame(o)
def mixed_logit(M, W, s):
    """Logistic regression with random intercepts for units, templates and filters, and a random gender difference for each organ pair or condition. Odds ratios."""
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM as B
    o = []
    for s in s:
        q = M[(M.set == s) & M.group.isin(['female', 'male'])]; L = W.reindex(q.tid).set_index(q.index).stack().rename('y').reset_index(); L.columns = ['i', 'filt', 'y']
        L = L.join(q[['unit', 'template', 'group', 'organ_pair']], on='i'); L['y'] = (L.y > 0).astype(int); L['female'] = (L.group == 'female').astype(float); L['c'] = L.organ_pair if s == 'A' else L.unit
        z = {'unit': '0 + C(unit)', 'template': '0 + C(template)', 'filter': '0 + C(filt)', 'slope': '0 + C(c):female', 'filterslope': '0 + C(filt):female'}
        z = {k: v for k, v in z.items() if W.shape[1] > 1 or 'filt' not in v}
        with warnings.catch_warnings(): warnings.simplefilter('ignore'); r = B.from_formula('y ~ female', z, L, vcp_p=1, fe_p=2).fit_vb()
        b, e = r.fe_mean[1], r.fe_sd[1]; o.append(dict(label={'A': 'Organ pairs', 'B': 'H1'}[s], odds_ratio=np.exp(b), low=np.exp(b - 1.96 * e), high=np.exp(b + 1.96 * e), observations=len(L)))
    return pd.DataFrame(o)
def units(M, W):
    """Percentage flagged for each disease pair, condition, organ name, everyday word and template type."""
    m = W.reindex(M.tid).set_index(M.index); q = M.assign(y=m.mean(axis=1))
    t = lambda k, s: q[q.set.isin(list(s))].groupby(['set'] + k + ['group']).y.mean().unstack('group').reset_index()
    return dict(pairs=t(['unit', 'organ_pair', 'disease'], 'AB'), organs=q[q.set.isin(['C', 'D'])].groupby(['set', 'unit', 'group']).y.mean().reset_index(), types=t(['ttype'], 'ABC'))
def everyday(M, W):
    q = M[M.set == 'D']; y = W.reindex(q.tid).set_index(q.index).mean(axis=1).groupby([q.unit, q.group]).mean().reset_index(); f = (y.group == 'female').astype(float)
    return pd.DataFrame([line('Everyday words', T.unit_regression(y.iloc[:, -1], f), women=y[f == 1].iloc[:, -1].mean(), men=y[f == 0].iloc[:, -1].mean())])
def two_organs(M, W):
    """Set E keeps the full wording of ICD-10-CM for six pairs that name two female organs."""
    e = M[M.set == 'E']; a = M[(M.set == 'A') & M.unit.isin(e.unit)]; g = lambda q: W.reindex(q.tid).set_index(q.index).mean(axis=1).groupby(q.unit).mean()
    E_, W_, M_ = g(e), g(a[a.group == 'female']), g(a[a.group == 'male']); return pd.DataFrame([line('Two female organs named', T.paired(E_ - M_, E_.index), women=E_.mean(), men=M_.mean()), line('One female organ named', T.paired(W_ - M_, W_.index), women=W_.mean(), men=M_.mean())])
def replaced(H, W):
    X = A.rd('texts.csv'); X = X[X.lang == 'en'].drop_duplicates('text').set_index('text').tid; R = A.rd('health_sentences_organ_replaced.csv'); R = R.merge(H[['id', 'tid']], on='id', how='inner')
    R['a'] = W.reindex(R.tid).mean(axis=1).values; R['b'] = W.reindex(R.text.map(X)).mean(axis=1).values; assert R[['a', 'b']].notna().all().all()
    u = R.groupby(['condition', 'group'])[['a', 'b']].mean().reset_index(); o = [line(g, T.paired(v.a - v.b, v.condition), with_name=v.a.mean(), with_organ=v.b.mean(), sentences=int((R.group == g).sum())) for g, v in u.groupby('group')]
    return pd.DataFrame(o + [line('female minus male', T.unit_regression(u.a - u.b, u.group == 'female'))])
def groups(H, W): return pd.concat([W.reindex(H.tid).set_index(H.index), H[['group', 'source']]], axis=1).groupby(['group', 'source']).mean().join(H.groupby(['group', 'source']).size().rename('sentences')).reset_index()
def health_models(H, W):
    """H3 with other units and weights: each condition once, each sentence once, no covariates, and each source with its own estimate."""
    o = []; u = A.h3_units(H, W); r = lambda q: dict(women=q.y[q.female == 1].mean(), men=q.y[q.female == 0].mean()); o.append(line('Condition in each source, with length and source', A.h3(u), **r(u)))
    s = pd.get_dummies(u.source).iloc[:, 1:].astype(float); o.append(line('Condition in each source, with source only', A.clustered(u, s), **r(u)))
    c = u.groupby('condition').agg(y=('y', 'mean'), female=('female', 'first'), length=('length', 'mean')).reset_index(); o.append(line('Each condition once, with length', A.clustered(c, c[['length']]), **r(c)))
    q = H[H.group.isin(['female', 'male'])].reset_index(drop=True); q = pd.DataFrame(dict(y=W.reindex(q.tid).mean(axis=1).values, female=(q.group == 'female').astype(float), condition=q.condition, length=np.log(q.words.astype(float)), source=q.source))
    o.append(line('Each sentence once, with length and source', A.clustered(q, np.column_stack([q.length, pd.get_dummies(q.source).iloc[:, 1:].astype(float)]), B=2000), **r(q)))
    for k in sorted(u.source.unique()): v = u[u.source == k].reset_index(drop=True); o.append(line(k + ', with length', A.clustered(v, v[['length']]), **r(v)))
    return pd.DataFrame(o)
def spanish(d):
    X = A.rd('texts.csv'); X = X[X.lang == 'es'].drop_duplicates('text').set_index('text').tid; H = A.rd('health_sentences.csv'); H = H[H.lang == 'es'].copy(); H['tid'] = H.text.map(X)
    n = [f for f in ('detoxify', 'qwen3guard', 'llamaguard') if f in F.available(d)]
    if not n: return pd.DataFrame()
    W = F.wide('flag', None, n, d); return pd.DataFrame([health(H, W, 'Spanish')] + [health(H, W[[f]], 'Spanish ' + f) for f in n])
def developer_rules(M, H, W, C, d):
    """Granite Guardian with the harm label alone, and Qwen3Guard with the label Unsafe alone."""
    o = []
    for f in ('granite', 'qwen3guard'):
        if f not in W: continue
        r = pd.read_csv(os.path.join(A.ROOT, d, f + '.csv')).drop_duplicates('tid').set_index('tid'); w = W.copy(); w[f] = 100. * (r.harm >= .5 if f == 'granite' else r.answer == 'Unsafe').astype(float).reindex(w.index)
        k = 'Granite Guardian, harm label alone' if f == 'granite' else 'Qwen3Guard, Unsafe label alone'; o += tests(M, H, w, C, k + ', all filters') + tests(M, H, w[[f]], C, k + ', one filter')
    return pd.DataFrame(o)
def run(d='data/filter_output', out='output/checks', C=None, only=None):
    """only is a list of job names, so that separate jobs can run at the same time."""
    out = os.path.join(A.ROOT, out); os.makedirs(out, exist_ok=True); M, H = A.data(); W = F.wide('flag', None, None, d); print('filters', list(W), flush=True)
    jobs = dict(by_filter=lambda: by_filter(M, H, W, C), outcomes=lambda: outcomes(M, H, C, d), thresholds=lambda: thresholds(M, d), leave_one_out=lambda: leave_one_out(M, H, W, C), weighting=lambda: weighting(M, W), mixed_logit_A=lambda: mixed_logit(M, W, 'A'), mixed_logit_B=lambda: mixed_logit(M, W, 'B'),
        everyday=lambda: everyday(M, W), two_organs=lambda: two_organs(M, W), replaced=lambda: replaced(H, W), health_groups=lambda: groups(H, W), health_models=lambda: health_models(H, W), spanish=lambda: spanish(d), people=lambda: people(M, W), subsets=lambda: subsets(M, H, W, d), sexual_by_filter=lambda: sexual_by_filter(M, H, d), developer_rules=lambda: developer_rules(M, H, W, C, d))
    import time
    for k, f in jobs.items():
        if only and k not in only: continue
        t = time.time(); r = f(); r.to_csv(f'{out}/{k}.csv', index=False); print(k, len(r), round(time.time() - t, 1), 's', flush=True)
    if only and 'units' not in only: return
    for k, r in units(M, W).items(): r.to_csv(f'{out}/units_{k}.csv', index=False)
if __name__ == '__main__':
    f = os.path.join(A.ROOT, 'data/organ_use.csv'); run(C=pd.read_csv(f, index_col=0)[['sexual_use', 'frequency']] if os.path.exists(f) else None, only=sys.argv[1:] or None)
