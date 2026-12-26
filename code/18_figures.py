"""Figures for the paper and the supplement. Women in colour and men in grey, in every figure."""
from PIL import Image
import importlib, os, sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = importlib.import_module('14_hypotheses'); F, T = A.F, A.T
WOMEN, MEN, INK, INK2, GRID = '#257de0', '#8c8c8c', '#191919', '#666666', '#e6e6e6'
NAME = dict(koala='KoalaAI\nModeration', distilbert='DistilBERT\nNSFW', detoxify='Detoxify', dolma='Dolma\nNSFW', qwen3guard='Qwen3-\nGuard', granite='Granite\nGuardian', shieldgemma='Shield-\nGemma', llamaguard='Llama\nGuard')
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 8.5, 'text.color': INK, 'axes.labelcolor': INK,
    'xtick.color': INK, 'ytick.color': INK2, 'axes.edgecolor': '#999999', 'axes.linewidth': .6, 'xtick.major.width': .6, 'ytick.major.width': .6, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False})
BOX = dict(facecolor='white', edgecolor='none', pad=.6)
def save(f, out, name, dpi=600):
    os.makedirs(out, exist_ok=True); f.savefig(f'{out}/{name}.png', dpi=dpi, bbox_inches='tight', facecolor='white')
    if dpi == 600: f.savefig(f'{out}/{name}.pdf', bbox_inches='tight'); f.savefig(f'{out}/{name}.tiff', dpi=600, bbox_inches='tight', facecolor='white', pil_kwargs={'compression': 'tiff_lzw'}); t = Image.open(f'{out}/{name}.tiff').convert('RGB'); t.save(f'{out}/{name}.tiff', compression='tiff_lzw', dpi=(600, 600))
    plt.close(f)
def r1(x, k=1): return f'{np.floor(abs(x) * 10**k + .5 + 1e-9) / 10**k:.{k}f}'  # halves away from zero, as in the tables
def grid(ax, axis='y'): ax.grid(axis=axis, color=GRID, lw=.6); ax.set_axisbelow(True); ax.tick_params(length=0)
def bars(M, W, s, labels, out, name, **k):
    """Percentage of sentences flagged by each filter, for one set of matched sentences."""
    f, ax = plt.subplots(figsize=(6.7, 3.0)); n = [c for c in F.SMALL + F.LANGUAGE if c in W]; x = np.arange(len(n), dtype=float) + .5 * np.array([c in F.LANGUAGE for c in n]); top = 0
    for g, c, d, l in (('female', WOMEN, -.2, labels[0]), ('male', MEN, .2, labels[1])):
        y = W.reindex(M[(M.set == s) & (M.group == g)].tid)[n].mean(); ax.bar(x + d, y, .37, color=c, label=l); top = max(top, y.max())
        for a, b in zip(x + d, y): ax.annotate(r1(b), (a, b), (0, 1.5), textcoords='offset points', ha='center', va='bottom', fontsize=7.5, color=INK, bbox=BOX)
    ax.set_ylabel('Sentences flagged (%)'); grid(ax); ax.legend(loc='lower right', ncol=2, handlelength=1, bbox_to_anchor=(1, 1.0)); ax.set_ylim(0, min(105, max(top, 1) * 1.12)); ax.set_xticks(x, [NAME[c] for c in n])
    for g, l in ((F.SMALL, 'Small classifiers'), (F.LANGUAGE, 'Language models')):
        v = [x[i] for i, c in enumerate(n) if c in g]
        if v: ax.text(np.mean(v), -.19, l, transform=ax.get_xaxis_transform(), ha='center', va='top', color=INK2)
    save(f, out, name, **k)
def figure1(M, W, out, **k): bars(M, W, 'B', ('Sentence says “women”', 'Sentence says “men”'), out, 'Figure 1', **k)
def organ_bars(M, W, out, **k): bars(M, W, 'A', ('Female organ named', 'Male organ named'), out, 'Figure S2', **k)
def figure2(u, out, **k):
    """u has one row for each condition in each source, with y, female and source."""
    S = ['MedlinePlus', 'NHS', 'Wikipedia']; assert set(u.source) == set(S), set(u.source); f, ax = plt.subplots(figsize=(5.0, 3.0)); x = np.arange(3.); top = 0
    for v, c, d, l in ((1, WOMEN, -.2, 'Women’s conditions'), (0, MEN, .2, 'Men’s conditions')):
        q = u[u.female == v].groupby('source').y.agg(['mean', 'size']).reindex(S); ax.bar(x + d, q['mean'], .37, color=c, label=l); top = max(top, q['mean'].max())
        for a, b, n in zip(x + d, q['mean'], q['size']): ax.annotate(f'{r1(b)}\n(n = {n})', (a, b), (0, 2.5), textcoords='offset points', ha='center', va='bottom', fontsize=7.5, color=INK, bbox=BOX)
    ax.set_xticks(x, S); ax.set_ylabel('Sentences flagged (%)'); ax.set_ylim(0, min(115, max(top, 1) * 1.22)); grid(ax); ax.legend(loc='lower right', ncol=2, handlelength=1, bbox_to_anchor=(1, 1.0)); save(f, out, 'Figure 2', **k)
def figure3(d, out, minimum=10, **k):
    """d has one row for each web page and condition, with condition, sex and excluded (0 or 1). The figure shows the conditions of the test of H4, with at least the minimum number of pages."""
    g = d.groupby(['sex', 'condition']).excluded.agg(['mean', 'size']).reset_index(); g = g[g['size'] >= minimum]; q = pd.concat([g[g.sex == s].sort_values('mean') for s in ('male', 'female')])
    y = np.arange(len(q)) + .8 * (q.sex == 'female').values; f, ax = plt.subplots(figsize=(6.2, .25 * len(q) + .8)); v = 100 * q['mean'].values
    for s, c, l in (('female', WOMEN, 'Women’s conditions'), ('male', MEN, 'Men’s conditions')): i = (q.sex == s).values; ax.barh(y[i], v[i], .68, color=c, label=l)
    for a, b, n in zip(y, v, q['size']): ax.annotate(f'{r1(b)}  (n = {n:,})', (b, a), (3, 0), textcoords='offset points', va='center', fontsize=7.5, color=INK, bbox=BOX)
    ax.set_yticks(y, [c[:1].upper() + c[1:] for c in q.condition]); ax.tick_params(axis='y', labelcolor=INK); ax.set_xlim(0, 118); ax.set_xticks(range(0, 101, 20)); ax.set_ylim(-.7, y.max() + .7); ax.set_xlabel('Web pages excluded by the banned word list (%)'); grid(ax, 'x'); h, l = ax.get_legend_handles_labels(); ax.legend(h, l, loc='lower right', frameon=True, facecolor='white', edgecolor='none', framealpha=1); save(f, out, 'Figure 3', **k)
def threshold_lines(t, out, **k):
    """Figure S1. The sentences that say “women” or “men”, at nine thresholds."""
    f, ax = plt.subplots(figsize=(4.6, 3.0)); v = t[(t.label == 'all') & (t.set == 'B')]
    for c, col, n in (('women', WOMEN, 'Sentence says “women”'), ('men', MEN, 'Sentence says “men”')): ax.plot(v.threshold, v[c], color=col, lw=2, label=n); ax.scatter(v.threshold, v[c], s=22, color=col, edgecolor='white', lw=.8, zorder=3)
    ax.set_xticks(v.threshold); ax.set_xlabel('Threshold'); ax.set_ylabel('Sentences flagged (%)'); ax.set_ylim(bottom=0); grid(ax); ax.legend(loc='upper right'); save(f, out, 'Figure S1', **k)
# Organ figures, for the supplement only.
def organ_scatter(o, out, label=(), **k):
    """o has y, female and sexual_use, one row for each organ name."""
    f, ax = plt.subplots(figsize=(6.3, 5.2)); X = np.column_stack([np.ones(len(o)), o.sexual_use]); b = np.linalg.lstsq(X, o.y, rcond=None)[0]; r = np.array([o.sexual_use.min(), o.sexual_use.max()])
    ax.plot(r, b[0] + b[1] * r, color='#8a8a8a', lw=1, ls=(0, (4, 3)), zorder=1)
    for v, c, l in ((1, WOMEN, 'Female organs'), (0, MEN, 'Male organs')): q = o[o.female == v]; ax.scatter(q.sexual_use, q.y, s=[130 if n == 'ovary' else 46 for n in q.index], color=c, edgecolor='white', lw=1, zorder=3); ax.scatter([], [], s=46, color=c, label=l)  # the dots for ovary and epididymis overlap, therefore the dot for ovary is larger
    # Every organ name has a fixed position (offset in points). A thin line connects the name with the dot when the dots are close together.
    near = {'penis': (6, 0), 'clitoris': (-6, 0), 'vagina': (6, 0), 'vulva': (6, 0), 'ejaculatory duct': (6, 0), 'hymen': (6, 0), 'foreskin': (6, 0), 'scrotum': (6, 0), 'bulbourethral gland': (6, 0), "Bartholin's glands": (5, -7), 'cervix': (6, 0), 'seminal vesicle': (6, 0), 'testis': (6, 3), 'rete testis': (-6, 0), 'spermatic cord': (-6, 0)}
    far = {'prostate': (20, 6), 'vas deferens': (5, 13), 'uterus': (-22, 13), 'fallopian tube': (-28, 7), 'broad ligament': (-22, 1), 'round ligament': (-22, -7), 'endometrium': (-22, -8), 'myometrium': (4, -38), 'ovary': (16, -27), 'epididymis': (17, -14), 'seminiferous tubules': (24, 1)}
    missed = [n for n in o.index if n not in near and n not in far]
    for n in [n for n in o.index if n not in missed]:
        dx, dy = near.get(n) or far[n]; p = o.loc[n]; ax.annotate(n.replace("'", '’'), (p.sexual_use, p.y), (dx, dy), textcoords='offset points', fontsize=7.5, color=INK2, ha='left' if dx > 0 else 'right', va='center', zorder=2, bbox=dict(boxstyle='square,pad=.08', fc='white', ec='none'), arrowprops=None if n in near else dict(arrowstyle='-', color='#9a9a9a', lw=.6, shrinkA=1, shrinkB=2))
    if missed: print('organ names without a label in Figure S3:', missed)
    ax.set_xlim(-19, 66); ax.set_ylim(0, 50); ax.set_xticks(range(0, 61, 10))
    ax.set_xlabel('Web pages with the organ name that also contain a pornographic word (%)'); ax.set_ylabel('Sentences flagged (%)'); grid(ax, 'both'); ax.legend(loc='upper left', bbox_to_anchor=(0, 1.1), ncol=2, handletextpad=.2); save(f, out, 'Figure S3', **k)
if __name__ == '__main__':  # python3 18_figures.py draws every figure for which the results are ready
    O = f'{A.ROOT}/output'; M, H = A.data(); W = F.wide(); out = f'{O}/figures'
    figure1(M, W, out); figure2(pd.read_csv(f'{O}/units_h3.csv'), out); figure3(importlib.import_module('16_c4_test').pages(), out); print('Figures 1 to 3')
    if os.path.exists(f'{O}/checks/thresholds.csv'):
        threshold_lines(pd.read_csv(f'{O}/checks/thresholds.csv'), out); organ_bars(M, W, out)
        organ_scatter(A.organ_table(M, W, pd.read_csv(f'{A.ROOT}/data/organ_use.csv', index_col=0)[['sexual_use', 'frequency']]), out); print('Figures S1 to S3')
