"""Count pages in one C4 file: pages excluded by the banned word list, pages on each condition, and pages with each organ name."""
import collections, csv, gzip, json, os, re, sys, time, urllib.parse, zlib
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms import WOMEN, MEN, ORGANS, PORN, MEDICAL
os.chdir(ROOT)
W = re.compile(r'\w+')
# The 377-word version of the list (commit 25e679f) is the version named in the code that built C4. The 403-word current version is counted separately.
BAD = [x for x in open('data_raw/ldnoobw_en_c4version.txt', encoding='utf8').read().split('\n') if x.strip()]
NEW = {x for x in open('data_raw/ldnoobw_en.txt', encoding='utf8').read().split('\n') if x.strip()} - set(BAD)
assert all(re.fullmatch(r'\w+', x) for x in NEW)
single = {b for b in BAD if re.fullmatch(r'\w+', b)}
multi = collections.defaultdict(list); emoji = []
for b in BAD:
    if b in single: continue
    t = W.findall(b)
    (multi[t[0]] if t else emoji).append(b)
RX = {b: re.compile(r'(?:\W|^)' + re.escape(b) + r'(?:\W|$)') for L in multi.values() for b in L}
def banned(low, tok):
    out = single & tok
    for f in multi.keys() & tok:
        for b in multi[f]:
            if b in low and RX[b].search(low): out.add(b)
    for b in emoji:
        if b in low: out.add(b)
    return out
C = [(sex, c, re.compile(r'(?<!\w)(?:' + '|'.join(re.escape(x) for x in sorted(v, key=len, reverse=True)) + r')(?:s|es)?(?!\w)'), v) for sex, D in (('female', WOMEN), ('male', MEN)) for c, v in D.items()]
ckey = collections.defaultdict(set)
for i, (_, _, _, v) in enumerate(C):
    for n in v:
        t = W.findall(n)
        for k in ([t[0]] if len(t) > 1 else [t[0], t[0]+'s', t[0]+'es']): ckey[k].add(i)
okey = collections.defaultdict(list)
for o, (_, v) in ORGANS.items():
    for n in v: okey[W.findall(n)[0]].append((o, n, re.compile(r'(?<!\w)' + re.escape(n) + r'(?!\w)')))
# Words for women and men, counted from the third file onwards (decision 27). The counts do not change which pages are kept.
GENDER = {'women': {'women'}, 'men': {'men'}, 'woman or women': {'woman', 'women'}, 'man or men': {'man', 'men'}}
def site(u):
    h = (urllib.parse.urlparse(u).hostname or '').lower(); p = h.split('.')
    if h.endswith('nhs.uk') or p[-1] in ('gov', 'mil') or (len(p) > 2 and p[-2] in ('gov', 'gob', 'gouv', 'govt', 'go')): return 'government'
    if p[-1] == 'edu' or (len(p) > 2 and p[-2] in ('edu', 'ac')): return 'education'
    if p[-1] in ('org', 'ngo') or (len(p) > 2 and p[-2] == 'org'): return 'organisation'
    return 'other'
def run(fn, limit=None):
    n = ex = ex_new = 0; bw = collections.Counter(); only = collections.Counter(); org = {o: collections.Counter() for o in ORGANS}; gen = {g: collections.Counter() for g in GENDER}; rows = []; t0 = time.time()
    os.makedirs('data_raw/c4_kept', exist_ok=True); keep = None if limit else gzip.open('data_raw/c4_kept/' + os.path.basename(fn).replace('.json.gz', '.jsonl.gz'), 'wt', encoding='utf8')
    with gzip.open(fn, 'rt', encoding='utf8') as h:
        try:
            for line in h:
                d = json.loads(line); low = d['text'].lower(); tok = set(W.findall(low)); b = banned(low, tok); new = NEW & tok; n += 1; ex_new += bool(b or new)
                if b:
                    ex += 1; bw.update(b)
                    if len(b) == 1: only.update(b)
                for g, v in GENDER.items():
                    if v & tok: c = gen[g]; c['pages'] += 1; c['excluded'] += bool(b); c['porn'] += bool((b | new) & PORN); c['porn_strict'] += bool(b & {'porn', 'porno', 'xxx'}); c['other_banned'] += bool(b - MEDICAL)
                for k in okey.keys() & tok:
                    for o, nm, rx in okey[k]:
                        if nm in low and rx.search(low): org[o]['_hit'] = 1
                hit = [o for o, c in org.items() if '_hit' in c]
                for o, c in org.items():
                    if c.pop('_hit', 0):
                        c['pages'] += 1; c['excluded'] += bool(b); c['porn'] += bool((b | new) & PORN); c['porn_strict'] += bool(b & {'porn', 'porno', 'xxx'}); c['other_banned'] += bool(b - MEDICAL)
                cand = set().union(*(ckey[k] for k in ckey.keys() & tok)) if ckey.keys() & tok else ()
                if keep and (hit or any(C[i][2].search(low) for i in cand)): keep.write(line)
                if cand:
                    head = low[:200]; url = urllib.parse.unquote(d['url']).lower(); uw = re.sub(r'[^a-z0-9]+', ' ', url); best = None
                    for i in cand:
                        sex, c, rx, v = C[i]; m = len(rx.findall(low))
                        if m >= 3 and (rx.search(head) or rx.search(uw)) and (best is None or m > best[0]): best = (m, sex, c)
                    if best:
                        rows.append([os.path.basename(fn)[:13], best[2], best[1], best[0], len(W.findall(low)), site(d['url']), int(bool(b)), int(bool(b or new)), int(bool((b | new) & PORN)), '|'.join(sorted(b)), d['url'], d['timestamp']])
                if limit and n >= limit: break
        except (EOFError, zlib.error): print('stopped at the end of a partial file', flush=True)
    if keep: keep.close()
    return dict(file=os.path.basename(fn), pages=n, excluded=ex, excluded_current_list=ex_new, seconds=round(time.time()-t0, 1), banned=dict(bw), only=dict(only), organs={o: dict(c) for o, c in org.items()}, gender_words={g: dict(c) for g, c in gen.items()}), rows
if __name__ == '__main__':
    fn = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
    s, rows = run(fn, lim)
    print(s['pages'], s['excluded'], s['excluded_current_list'], round(100*s['excluded']/s['pages'], 3), s['seconds'], len(rows))
    if lim is None:
        o = 'data/c4_counts/' + os.path.basename(fn).replace('.json.gz', ''); os.makedirs('data/c4_counts', exist_ok=True)
        json.dump(s, open(o + '.json', 'w'), ensure_ascii=False)
        with open(o + '_condition_pages.csv', 'w', newline='', encoding='utf8') as h:
            w = csv.writer(h); w.writerow(['file','condition','sex','mentions','words','site','excluded','excluded_current_list','porn_word','banned_words','url','timestamp']); w.writerows(rows)
