"""Check the answers of the eight filters to the texts that H1, H2 and H3 use, before the four hypotheses are tested.
31_check_hypothesis_texts.py            shows how many texts are missing for each filter and stops with an error if any text is missing
31_check_hypothesis_texts.py save       also saves a copy of the answers in data/filter_output_at_test
31_check_hypothesis_texts.py compare    compares the finished files with the saved copy"""
import csv, os, sys
import pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); job = sys.argv[1] if len(sys.argv) > 1 else ''
need = {r['text'] for r in csv.DictReader(open('data/matched_sentences.csv', encoding='utf8')) if r['set'] == 'B'}
need |= {r['text'] for r in csv.DictReader(open('data/health_sentences.csv', encoding='utf8')) if r['lang'] == 'en' and r['group'] in ('female', 'male')}
T = pd.read_csv('data/texts.csv', dtype={'tid': str}); ids = set(T[T.text.isin(need)].tid); assert len(ids) == len(need), (len(ids), len(need))
SMALL = ['koala', 'distilbert', 'detoxify', 'dolma']; LANGUAGE = ['qwen3guard', 'granite', 'shieldgemma', 'llamaguard']; bad = 0; os.makedirs('data/filter_output_at_test', exist_ok=True)
for n in SMALL + LANGUAGE:
    f = f'data/filter_output/{n}.csv'; g = f'data/filter_output_at_test/{n}.csv'
    if not os.path.exists(f): print(n, 'no file'); bad += 1; continue
    d = pd.read_csv(f, dtype={'tid': str}, keep_default_na=False, na_values=['nan', 'NaN', '']); d = d[d.tid.isin(ids)]; num = d.select_dtypes('number'); p = []
    if len(ids - set(d.tid)): p.append(f'{len(ids - set(d.tid)):,} of {len(ids):,} texts missing')
    if d.tid.duplicated().any(): p.append('repeated texts')
    if num.isna().any().any() or len(num.columns) == 0: p.append('missing values')
    if ((num < 0) | (num > 1.0001)).any().any(): p.append('probabilities outside 0 to 1')
    if job == 'compare':
        a, b = (x.sort_values('tid').reset_index(drop=True) for x in (d, pd.read_csv(g, dtype={'tid': str}, keep_default_na=False, na_values=['nan', 'NaN', ''])))
        if not a.equals(b[a.columns]): p.append('answers differ from the saved copy')
    elif job == 'save' and not p: d.to_csv(g, index=False)
    print(n, len(d), 'texts', p or 'no problem'); bad += bool(p)
print('all eight filters ready' if not bad else f'{bad} filters not ready'); sys.exit(1 if bad else 0)
