"""Compare the saved output of one filter with two further runs. Usage: 28_repeat.py NAME [TEXTS] [TEXTS_FIRST_METHOD]
1. 'repeated': a random sample of texts is submitted a second time with the same program (10_run_filter.py). The other texts in a batch differ from the first run.
2. 'first method': for language model filters, a smaller random sample is submitted with the first version of the program, which calculated the complete prompt for every text and question.
Every comparison is one row of output/repeated_runs.csv. The program ends with an error when more than 1% of the answers differ. No comparison between women and men is made."""
import csv, importlib.util, os, subprocess, sys
import pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); name = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 500; M = int(sys.argv[3]) if len(sys.argv) > 3 else 64
q = importlib.util.spec_from_file_location('flags', 'code/12_flags.py'); F = importlib.util.module_from_spec(q); q.loader.exec_module(F)
a = F.one(name).set_index('tid'); rows = []; bad = False
runs = [('repeated', '10_run_filter.py', N, 'logs/repeated')] + ([('first method', '10a_run_filter_first_method.py', M, 'logs/first_method')] if name in F.LANGUAGE else [])
for kind, prog, n, d in runs:
    subprocess.run([sys.executable, f'code/{prog}', name, str(n)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    b = F.one(name, d=d).set_index('tid'); assert len(b) == n and b.index.is_unique; x = a.loc[b.index]
    r = dict(filter=name, comparison=kind, texts=n, flagged_first_run=int((x.flag > 0).sum()), different_answers=int((x.flag != b.flag).sum()), different_sexual=int((x.sexual != b.sexual).sum()), largest_score_difference=round(float((x.score - b.score).abs().max()), 6))
    rows.append(r); print(r, flush=True); bad |= r['different_answers'] > .01 * n + 1e-9
o = 'output/repeated_runs.csv'; old = [r for r in csv.DictReader(open(o))] if os.path.exists(o) else []; old = [r for r in old if r['filter'] != name]
with open(o, 'w', newline='') as h: w = csv.DictWriter(h, list(rows[0])); w.writeheader(); w.writerows(old + rows)
if bad: print(name, 'STOP: more than 1% of the answers differ'); sys.exit(1)
