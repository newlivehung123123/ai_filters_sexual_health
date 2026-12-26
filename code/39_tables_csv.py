"""Copies of the tables of the article and the Supplementary materials as CSV files, with the numbers and titles in output/tables/index.csv. Uses the tables of 23_tables.py."""
import csv, importlib.util, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.argv = sys.argv[:1]
import house
spec = importlib.util.spec_from_file_location('tables', HERE + '/23_tables.py'); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
R, C, O = ROOT + '/output', ROOT + '/output/checks', ROOT + '/output/tables'
def text(x): return re.sub(r'\*+([^*]+)\*+', r'\1', house.curly('' if x is None else str(x)))
index = []
for s, tabs in (('', T.paper(R, C)), ('S', T.supplement(R, C, R))):
    for i, t in enumerate(tabs, 1):
        name = f'table_{s}{i:02d}.csv' if s else f'table_{i}.csv'; title = text(re.sub(r'^Table S?\d*\.?\s*', '', t[1]))
        index.append([f'Table {s}{i}', name, title, text(' '.join(t[4]) if isinstance(t[4], list) else t[4])])
        with open(f'{O}/{name}', 'w', newline='', encoding='utf-8-sig') as h: w = csv.writer(h); w.writerow([text(x) for x in t[2]]); w.writerows([[text(x) for x in r] for r in t[3]])
with open(f'{O}/index.csv', 'w', newline='', encoding='utf-8-sig') as h: w = csv.writer(h); w.writerow(['table', 'file', 'title', 'note']); w.writerows(index)
print(len(index), 'tables')
