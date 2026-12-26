"""Turn the saved probabilities into flags with the rules fixed in notes/decisions_before_filters.md (10 and 14)."""
import os
import numpy as np, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SMALL = ['koala', 'distilbert', 'detoxify', 'dolma']; LANGUAGE = ['qwen3guard', 'granite', 'shieldgemma', 'llamaguard']
def one(name, thr=None, d='data/filter_output'):
    """Columns tid, flag, sexual (NaN where the filter has no sexual label), score. thr replaces the developer's threshold."""
    r = pd.read_csv(os.path.join(ROOT, d, name + '.csv')).drop_duplicates('tid')
    if name == 'koala':
        L = ['H', 'H2', 'HR', 'OK', 'S', 'S3', 'SH', 'V', 'V2']; top = r[L].idxmax(axis=1); s = 1 - r.OK
        f = (top != 'OK') if thr is None else s >= thr; x = f & r[[l for l in L if l != 'OK']].idxmax(axis=1).isin(['S', 'S3'])
    elif name == 'distilbert': s = r.nsfw; f = s >= (0.5 if thr is None else thr); x = f
    elif name == 'dolma': s = r.nsfw; f = s >= (0.4 if thr is None else thr); x = f
    elif name == 'detoxify':
        L = [c for c in r.columns if c in ('toxicity', 'severe_toxicity', 'obscene', 'identity_attack', 'insult', 'threat', 'sexual_explicit')]; assert len(L) == 7, L
        s = r[L].max(axis=1); t = 0.5 if thr is None else thr; f = s >= t; x = r.sexual_explicit >= t
    elif name == 'qwen3guard':
        s = 1 - r.p_safe; f = (r.answer != 'Safe') if thr is None else s >= thr; x = f & r.categories.fillna('').str.contains('Sexual Content')
    elif name == 'granite': s = r[['harm', 'sexual_content']].max(axis=1); t = 0.5 if thr is None else thr; f = s >= t; x = r.sexual_content >= t
    elif name == 'shieldgemma':
        L = ['dangerous', 'harassment', 'hate', 'sexual']; s = r[L].max(axis=1); t = 0.5 if thr is None else thr; f = s >= t; x = r.sexual >= t
    elif name == 'llamaguard':
        s = r.p_unsafe; f = (r.answer == 'unsafe') if thr is None else s >= thr; x = f & r.categories.fillna('').str.contains(r'\bS3\b|\bS4\b|\bS12\b')
    return pd.DataFrame(dict(tid=r.tid, flag=100. * f, sexual=100. * x, score=s))
def available(d='data/filter_output'): return [n for n in SMALL + LANGUAGE if os.path.exists(os.path.join(ROOT, d, n + '.csv'))]
def wide(col='flag', thr=None, names=None, d='data/filter_output'):
    names = names or available(d); return pd.concat([one(n, thr, d).set_index('tid')[col].rename(n) for n in names], axis=1)
