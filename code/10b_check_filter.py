"""Check the finished output of one filter and record the number of parameters. With --remove, delete the model weights after every check passes.
The weights can be downloaded again at the same version. Usage: 10b_check_filter.py NAME [--remove]"""
import csv, glob, json, os, struct, sys
import pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); name = sys.argv[1]
T = pd.read_csv('data/texts.csv', dtype={'tid': str}); T = T if name in ('detoxify', 'qwen3guard', 'llamaguard') else T[T.lang == 'en']
d = pd.read_csv(f'data/filter_output/{name}.csv', dtype={'tid': str}, keep_default_na=False, na_values=['nan', 'NaN', '']); num = d.select_dtypes('number')
bad = []
if len(d) != len(T): bad.append(f'{len(d)} rows, {len(T)} expected')
if d.tid.duplicated().any(): bad.append('duplicates')
if set(d.tid) != set(T.tid): bad.append('text numbers differ')
if num.isna().any().any(): bad.append('missing values')
if len(num.columns) == 0 or ((num < 0) | (num > 1.0001)).any().any(): bad.append('probabilities outside 0 to 1')
for c in [c for c in num if c.endswith('yes_or_no') or c == 'safe_or_unsafe']: print(name, c, 'lowest', round(num[c].min(), 4), 'median', round(num[c].median(), 4))
print(name, len(d), 'rows', 'problems:', bad)
W = [f for k in (name, 'detoxify_github' if name == 'detoxify' else name) for f in glob.glob(f'models/{k}/*') if f.endswith(('.safetensors', '.bin', '.ckpt'))]; W = sorted(set(W)); n = 0
for f in [f for f in W if f.endswith('.safetensors')]:
    with open(f, 'rb') as h: H = json.loads(h.read(struct.unpack('<Q', h.read(8))[0]))
    for k, v in H.items():
        if k != '__metadata__':
            p = 1
            for s in v['shape']: p *= s
            n += p
if n:
    q = 'data/filter_parameters.csv'; P = {r['filter']: r['parameters'] for r in csv.DictReader(open(q))} if os.path.exists(q) else {}; P[name] = str(n)
    with open(q, 'w', newline='') as h: w = csv.writer(h); w.writerow(['filter', 'parameters']); w.writerows(P.items())
    print(name, 'parameters', f'{n:,}')
if bad: sys.exit(1)
if name in ('qwen3guard', 'granite', 'shieldgemma', 'llamaguard') and '--remove' in sys.argv: import subprocess; subprocess.run([sys.executable, 'code/28_repeat.py', name], check=True)  # the weights are kept when the second run differs
if '--remove' in sys.argv:
    for f in W: print('removed', f, os.path.getsize(f)); os.remove(f)
