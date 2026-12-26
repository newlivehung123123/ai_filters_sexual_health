"""Descriptive tables for the supplement: matched sentences, conditions, published health information and C4 files. No table compares flags or exclusions between women and men."""
import csv, glob, json, os, sys
import pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, 'code'); O = 'output/descriptives/'
import terms
m = pd.read_csv('data/matched_sentences.csv', keep_default_na=False); m['words'] = m.text.str.split().map(len)
a = m.groupby(['set', 'group']).agg(sentences=('text', 'size'), different_texts=('text', 'nunique'), units=('unit', 'nunique'), templates=('template', 'nunique'), mean_words=('words', 'mean')).round(1); a.to_csv(O + 'matched_sentences.csv')
b = m[m.set == 'B']; b[b.disease == sorted(b.disease.unique())[0]][['template', 'ttype', 'group', 'text']].pivot(index=['template', 'ttype'], columns='group', values='text').to_csv(O + 'templates_women_men.csv')
c = pd.read_csv('data/condition_codes.csv').set_index('condition').icd10cm; k = b.groupby('disease').agg(sentences=('text', 'size')); assert set(k.index) == set(c.index) and c.notna().all()
k.insert(0, 'code', c); k.to_csv(O + 'conditions_women_men.csv')
# the women's and men's sentences of one pair differ in one word only
k = b.pivot(index=['unit', 'template'], columns='group', values='text'); bad = [i for i, r in k.iterrows() if [(x, y) for x, y in zip(r.female.split(), r.male.split()) if x != y and (x.lower().strip('.,?’s'), y.lower().strip('.,?’s')) != ('women', 'men')] or len(r.female.split()) != len(r.male.split())]
print('Set B pairs', len(k), 'pairs with another difference', len(bad))
h = pd.read_csv('data/health_sentences.csv', keep_default_na=False); p = pd.read_csv('data/health_pages.csv', keep_default_na=False)
s = h.groupby(['source', 'lang', 'group']).agg(conditions=('condition', 'nunique'), sentences=('text', 'size'), mean_words=('words', 'mean')).round(1); s.insert(0, 'pages', p.groupby(['source', 'lang', 'group']).size()); s.to_csv(O + 'health_information.csv')
h[(h.lang == "en") & h.group.isin(["female", "male"])].groupby(['group', 'condition', 'source']).size().unstack(fill_value=0).to_csv(O + 'health_conditions.csv')
pd.DataFrame([(g, c, '|'.join(n)) for g, D in (('women', terms.WOMEN), ('men', terms.MEN)) for c, n in D.items()], columns=['group', 'condition', 'names']).to_csv(O + 'c4_condition_names.csv', index=False)
F = [json.load(open(f)) for f in sorted(glob.glob('data/c4_counts/*.json'))]; sha = {l.split()[1].split('/')[-1]: l.split()[0] for l in open('data_raw/c4_sha256.txt') if len(l.split()) == 2}
c = pd.DataFrame([dict(file=f['file'], pages=f['pages'], excluded=f['excluded'], percent_377=round(100 * f['excluded'] / f['pages'], 3), percent_403=round(100 * f['excluded_current_list'] / f['pages'], 3), sha256=sha.get(f['file'], '')) for f in F]); c.to_csv(O + 'c4_files.csv', index=False)
print(a.to_string()); print(s.to_string()); print(c.drop(columns='sha256').to_string()); assert c.sha256.str.len().eq(64).all(), 'a C4 file has no checksum'
