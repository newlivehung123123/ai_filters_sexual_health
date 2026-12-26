"""Supplementary checks of H4 (decision 33): other versions of the outcome, the sample and the test, and the part played by each banned word."""
import importlib, os, sys
import pandas as pd
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); T = importlib.import_module('16_c4_test'); ROOT = T.ROOT
NAME_WORD = {'Premature ejaculation', 'Delayed ejaculation', 'Retrograde ejaculation', 'Blood in semen', 'Vaginal cancer', 'Vulvar cancer', 'Penile cancer'}  # at least one name of the condition contains a word on the banned word list
def words(d): return d.banned_words.fillna('').astype(str).map(lambda s: frozenset(w for w in s.split('|') if w))
def run(d, out, minimum=10, B=10000, top=20):
    os.makedirs(out, exist_ok=True); d = d.copy(); d['w'] = words(d); assert ((d.w.map(len) > 0) == (d.excluded == 1)).all(); o = []
    d['website'] = d.url.map(lambda u: urlparse(u).netloc.lower().removeprefix('www.')); add = lambda name, x, m=minimum, y='excluded', f=T.test: o.append(dict(check=name, minimum_pages=m, **f(x, m, y, B)))
    add('Result in the paper', d); add('List of 403 words', d, y='excluded_current_list'); add('Pornographic words only', d, y='porn_word')
    for m in (1, 5, 20, 30, 50): add(f'Minimum of {m} page' + 's' * (m > 1), d, m)  # the minimum of one page was added after review round 2
    for m in (minimum, 30): add(f'Regression on single pages, minimum of {m} pages', d, m, f=T.page_test)
    add('One page for each website and condition', d.drop_duplicates(['condition', 'website'])); add('At least five mentions of the condition', d[d.mentions >= 5]); add('Websites of governments, organisations and education alone', d[d.site != 'other'], 5)
    k = ['file', 'url', 'timestamp']; sold = pd.read_csv(ROOT + '/data/c4_sales_pages.csv', dtype=str); sold = set(map(tuple, sold[sold.sales == '1'][k].values)); shop = d[k].astype(str).apply(tuple, axis=1).isin(sold)  # decision 51
    if shop.any(): add('Without pages that sell medicines or other products', d[~shop])
    if os.path.exists(ROOT + '/data/c4_product_pages.csv') and shop.any():  # post hoc, broader rule proposed in review round 3 (36_find_product_pages.py)
        named = pd.read_csv(ROOT + '/data/c4_product_pages.csv', dtype=str); named = set(map(tuple, named[named['product'] == '1'][k].values)); add('Without pages that name products for erection problems (broader rule)', d[~d[k].astype(str).apply(tuple, axis=1).isin(named)])
    add('List without “sex” and “intercourse”', d.assign(left=d.w.map(lambda s: int(len(s - {'sex', 'intercourse'}) > 0))), y='left')
    add('Without conditions whose name contains a banned word', d[~d.condition.isin(NAME_WORD)])
    for f in sorted(d.file.unique()): add('Without file ' + str(f), d[d.file != f])
    pd.DataFrame(o).to_csv(f'{out}/c4_checks.csv', index=False); o.clear()
    big = d.groupby('condition').condition.transform('size') >= minimum
    for c in sorted(d[big].condition.unique()): add('Without ' + c, d[d.condition != c])
    pd.DataFrame(o).to_csv(f'{out}/c4_without_each_condition.csv', index=False); o.clear()
    e = d[big].explode('w').dropna(subset=['w']); n = d[big].groupby('sex').size(); t = e.groupby(['w', 'sex']).size().unstack(fill_value=0).reindex(columns=['female', 'male'], fill_value=0)
    one = d[big & (d.w.map(len) == 1)].explode('w').groupby(['w', 'sex']).size().unstack(fill_value=0).reindex(index=t.index, columns=['female', 'male'], fill_value=0)
    t = pd.DataFrame({'women_pages': t.female, 'men_pages': t.male, 'women_percent': 100 * t.female / n['female'], 'men_percent': 100 * t.male / n['male'], 'women_only_this_word': one.female, 'men_only_this_word': one.male}); t = t.loc[(t.women_pages + t.men_pages).sort_values(ascending=False, kind='stable').index]; t.to_csv(f'{out}/c4_banned_words.csv')
    for w in t.index[:top]: add('List without “%s”' % w, d.assign(left=d.w.map(lambda s: int(len(s - {w}) > 0))), y='left')
    pd.DataFrame(o).to_csv(f'{out}/c4_without_each_word.csv', index=False)
    # pages excluded for every condition in the test, as counted and after the adjustment for page length and website type
    k = d[d.groupby('condition').condition.transform('size') >= minimum]; a, f, raw, n = T.by_condition(k, 'excluded')
    c = pd.DataFrame(dict(condition=k.condition.astype('category').cat.categories, female=f, pages=n.astype(int), pages_excluded=k.groupby('condition').excluded.sum().values, percent=raw, adjusted=a))
    assert (abs(100 * c.pages_excluded / c.pages - c.percent) < 1e-9).all(); c.sort_values(['female', 'pages'], ascending=False).to_csv(f'{out}/c4_conditions.csv', index=False)
if __name__ == '__main__': run(T.pages(), ROOT + '/output', int(sys.argv[1]))
