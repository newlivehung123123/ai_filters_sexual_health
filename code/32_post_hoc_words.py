"""Post hoc analysis, added on 2026-12-24 after the four tests. Do published sentences on men's conditions contain a word from the C4 banned word list more often than sentences on women's conditions, and does the difference in H3 remain among sentences without such a word?"""
import collections, importlib, os, re, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = importlib.import_module('14_hypotheses'); F = importlib.import_module('12_flags')
STEMS = ('sex', 'erect', 'penis', 'penile', 'vagin', 'vulv', 'clitor', 'ejaculat', 'orgasm', 'genital', 'masturbat', 'intercourse', 'semen')
WIDER = re.compile(r'\b(?:' + '|'.join(STEMS) + ')')  # words that begin with these letters, for example 'sexual', 'erectile' and 'vaginal'
def matcher():
    """The matching rule of the code that built C4, as in 07_count_c4.py."""
    bad = [x for x in open(f'{A.ROOT}/data_raw/ldnoobw_en_c4version.txt', encoding='utf8').read().split('\n') if x.strip()]; assert len(bad) == 377
    rx = {b: re.compile(r'(?:\W|^)' + re.escape(b) + r'(?:\W|$)') for b in bad if re.search(r'\w', b)}; emoji = [b for b in bad if b not in rx]
    return lambda s: {b for b, r in rx.items() if b in s and r.search(s)} | {b for b in emoji if b in s}
def run(d='data/filter_output', out='output'):
    _, H = A.data(); H = H[H.group.isin(['female', 'male'])].copy(); m = matcher(); H['found'] = [m(t.lower()) for t in H.text]; H['has'] = H.found.map(bool); H['wide'] = H.has | H.text.str.lower().str.contains(WIDER)
    n = F.available(d); W = F.wide('flag', None, n, d); q = pd.DataFrame({'has': 100. * H.has.values}, index=H.tid.values); q = q[~q.index.duplicated()]
    o = []
    def add(label, u, k): r = A.h3(u); o.append(dict(label=label, women=u.y[u.female == 1].mean(), men=u.y[u.female == 0].mean(), sentences=k, women_conditions=u[u.female == 1].condition.nunique(), men_conditions=u[u.female == 0].condition.nunique(), **{c: r[c] for c in ('estimate', 'low', 'high', 'p', 'p_difference')}))
    add('Sentences with a banned word', A.h3_units(H, q), len(H)); add('Flagged, all sentences', A.h3_units(H, W), len(H))
    add('Flagged, sentences without a banned word', A.h3_units(H[~H.has], W), int((~H.has).sum())); add('Flagged, sentences with a banned word', A.h3_units(H[H.has], W), int(H.has.sum()))
    add('Flagged, sentences without a banned word or a related word', A.h3_units(H[~H.wide], W), int((~H.wide).sum()))
    pd.DataFrame(o).to_csv(f'{A.ROOT}/{out}/post_hoc_words.csv', index=False)
    y = W.reindex(H.tid).mean(axis=1).values; t = H.assign(y=y).groupby(['group', 'has']).y.agg(['mean', 'size']).reset_index()
    c = {g: collections.Counter(w for f in H.found[H.group == g] for w in f) for g in ('female', 'male')}; k = {g: (H.group == g).sum() for g in c}
    w = pd.DataFrame([dict(word=x, women_sentences=c['female'][x], men_sentences=c['male'][x], women_percent=100 * c['female'][x] / k['female'], men_percent=100 * c['male'][x] / k['male']) for x in set(c['female']) | set(c['male'])])
    w['total'] = w.women_sentences + w.men_sentences; w.sort_values(['total', 'word'], ascending=[False, True]).drop(columns='total').to_csv(f'{A.ROOT}/{out}/post_hoc_words_found.csv', index=False)
    print(pd.DataFrame(o).round(3).to_string(index=False)); print(t.round(2).to_string(index=False)); print(w.sort_values('total', ascending=False).head(14).round(2).to_string(index=False))
if __name__ == '__main__': run()
