"""Split the published health information of MedlinePlus, the NHS and English Wikipedia into sentences, before any filter is run."""
import csv, hashlib, html, json, os, random, re, xml.etree.ElementTree as ET
from html.parser import HTMLParser
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
ABB = r'(?:e\.g|i\.e|etc|vs|Dr|Mr|Mrs|Ms|Prof|St|No|Fig|approx|al|U\.S|U\.K|a\.m|p\.m|spp|sp|var|cf|ca|Jr|Inc|Vol|[A-Z])\.$'
def split(t):
    t = re.sub(r'\s+', ' ', t).strip(); out = ['']
    for p in re.split(r'(?<=[.!?])(?=[\s”")’])(?=[”")’]*\s+[“"(‘]?[A-Z0-9¿¡ÁÉÍÓÚÑ])', t):
        m = re.match(r'^([”")’]*)(\s*)(.*)$', p, re.S)
        if out[-1] and re.search(ABB, out[-1]): out[-1] += p
        else: out[-1] += m.group(1); out.append(m.group(3))
    return [x.strip() for x in out if x.strip()]
class Blocks(HTMLParser):
    """Paragraphs and list items. A list item is joined to the sentence that introduces the list, for example “Symptoms include” + “itching”."""
    def __init__(s): super().__init__(); s.skip = 0; s.cur = None; s.buf = ''; s.link = ''; s.inlink = 0; s.out = []; s.lead = ['']; s.depth = 0; s.attr = ''
    def handle_starttag(s, t, a):
        a = dict(a); c = a.get('class', '') or ''
        if t in ('script', 'style', 'svg', 'nav', 'form', 'button', 'figure', 'video'): s.skip += 1
        elif t in ('p', 'li', 'h1', 'h2', 'h3', 'h4', 'summary', 'caption', 'td', 'th'): s.flush(); s.cur = t; s.attr = c
        elif t in ('ul', 'ol'): s.flush(); s.depth += 1; s.lead.append(s.last if getattr(s, 'last', '').endswith(':') else '')
        elif t == 'a': s.inlink = 1
        elif t == 'br': s.buf += ' '
        elif t == 'span' and 'hidden' in c: s.skip += 1; s.hid = getattr(s, 'hid', 0) + 1
    def handle_endtag(s, t):
        if t in ('script', 'style', 'svg', 'nav', 'form', 'button', 'figure', 'video'): s.skip = max(0, s.skip-1)
        elif t == 'span' and getattr(s, 'hid', 0): s.hid -= 1; s.skip = max(0, s.skip-1)
        elif t in ('p', 'li', 'h1', 'h2', 'h3', 'h4', 'summary', 'caption', 'td', 'th'): s.flush()
        elif t in ('ul', 'ol'): s.flush(); s.depth = max(0, s.depth-1); s.lead = s.lead[:-1] or ['']; s.last = ''
        elif t == 'a': s.inlink = 0
    def handle_data(s, d):
        if not s.skip and s.cur:
            s.buf += d
            if s.inlink: s.link += d
    def flush(s):
        b = re.sub(r'\s+', ' ', s.buf).strip(); L = re.sub(r'\s+', ' ', s.link).strip(); c = s.cur; s.buf = s.link = ''; s.cur = None
        if not b: return
        end = b.endswith(':'); lead = split(b)[-1] if end else ''
        if c == 'li' and s.depth:
            ld = s.lead[-1].rstrip(': ')
            if ld:
                w = b.split()[0]; low = b if (len(w) > 1 and w[:2].isupper()) or w in ('I', 'Pap') else b[0].lower() + b[1:]
                b = ld + ' ' + low.rstrip(' ,;'); lead = split(b)[-1] if end else ''
                b = re.sub(r'\s+(?:and|or|y|o)$', '', b)
                if b[-1] not in '.!?': b += '.'
            elif L == b: return
            if not end: s.out.append(b)
        elif c in ('p', 'li') and 'attribution' not in s.attr and L != b and not re.match(r'(Page last reviewed|Next review due|Media last reviewed|Media review due|NIH:|Source:)', b):
            if not end: s.out.append(b)
            elif len(split(b)) > 1: s.out.append(' '.join(split(b)[:-1]))
        s.last = lead
def blocks(h): p = Blocks(); p.feed(h); p.flush(); return p.out
def units(paras):
    seen, out = set(), []
    for q in paras:
        for x in split(q):
            if len(re.findall(r'\w+', x)) >= 4 and not x.endswith(':') and x not in seen: seen.add(x); out.append(x)
    return out
rows, info = [], []
def add(source, lang, title, group, paras, cond=None):
    U = units(paras); cond = COND.get((source, title), cond or title)
    info.append([source, lang, title, cond, group, len(U), sum(len(re.findall(r'\w+', u)) for u in U)])
    for i, u in enumerate(U): rows.append([f'H-{source[0]}{lang}-{len(info):04d}-{i:04d}', source, lang, title, cond, group, len(re.findall(r'\w+', u)), u])
# One name for a condition that is in two or three sources, for standard errors and random exchanges by condition
COND = json.load(open('data/condition_names.json')) if os.path.exists('data/condition_names.json') else {}
COND = {tuple(k.split('|')): v for k, v in COND.items()}
# --- MedlinePlus. Labels corrected before any filter was run; reasons in notes/decisions_before_filters.md
TOBOTH = {'HPV', 'Trichomoniasis', 'Yeast Infections', 'Pelvic Pain'}
TOPREG = {'Preterm Labor', 'Breastfeeding'}; KEEP = {'Female Infertility', 'Primary Ovarian Insufficiency', 'Tubal Ligation', 'Vasectomy'}
DROP = {'Anatomy', 'Child Sexual Abuse', 'Reproductive Hazards', 'Assisted Reproductive Technology'}
T, es = {}, {}
for ev, e in ET.iterparse('data_raw/health/mplus_topics_2026-12-18.xml'):
    if e.tag != 'health-topic': continue
    g = [(x.text or '') for x in e.findall('group')]; t = e.get('title'); s = html.unescape(e.findtext('full-summary') or '')
    F = any(re.search('Female Reproductive|reproductor femenino', x) for x in g); M = any(re.search(r'\bMale Reproductive|reproductor masculino', x) for x in g); P = any(re.search('Pregnancy|Embarazo', x) for x in g)
    m = e.find('language-mapped-topic')
    if e.get('language') == 'English':
        k = 'both' if F and M else 'female' if F else 'male' if M else 'pregnancy' if P else 'unrelated'
        if P and k == 'female' and t not in KEEP or t in TOPREG: k = 'pregnancy'
        if t in TOBOTH: k = 'both'
        if t in DROP: k = 'drop'
        T[e.get('id')] = (t, k, s)
    else: es[m.get('id') if m is not None else None] = (t, s)
    e.clear()
un = sorted((t, i) for i, (t, k, s) in T.items() if k == 'unrelated' and not re.search(r'sex|abuse|violence|assault|traffick|rape|HIV|breast|puberty|lice', t, re.I) and len(s) > 300)
pick = {i for t, i in random.Random(20261223).sample(un, 100)}
for i, (t, k, s) in sorted(T.items(), key=lambda z: z[1][0]):
    if k == 'drop' or (k == 'unrelated' and i not in pick): continue
    add('MedlinePlus', 'en', t, k, blocks(s))
    if i in es and k != 'unrelated': add('MedlinePlus', 'es', t, k, blocks(es[i][1]))
# --- NHS
for t, v in sorted(json.load(open('data_raw/health/nhs_pages.json')).items()):
    P = []
    for u, h in v['pages'].items():
        i = h.find('<main'); P += blocks(h[i:h.find('</main>')])
    add('NHS', 'en', t, v['group'], P)
# --- English Wikipedia: pages reached twice through a redirect are used once; two names lead to pages on both sexes
W = json.load(open('data_raw/health/wikipedia_pages.json')); seen = set()
WBOTH = {'Lichen sclerosus', 'Leukoplakia', 'Dyspareunia'}  # both sexes can have the condition
WANATOMY = {'Testicle'}  # an anatomy page, not a page on a condition
for t, v in sorted(W.items(), key=lambda z: (z[0] != z[1]['title'], z[0])):
    if v['pageid'] in seen or not v['text'] or v['title'].startswith('Template:') or v['title'] in WANATOMY: continue
    seen.add(v['pageid']); x = re.split(r'\n=+ (?:References|See also|External links|Further reading|Notes|Bibliography|Sources|Citations) =+\n', v['text'])[0]
    add('Wikipedia', 'en', v['title'], 'both' if v['title'] in WBOTH else v['group'], [l for l in x.split('\n') if l.strip() and not l.startswith('=')])
for n, H, R in (('health_sentences', ['id','source','lang','title','condition','group','words','text'], rows), ('health_pages', ['source','lang','title','condition','group','sentences','words'], info)):
    with open(f'data/{n}.csv', 'w', newline='', encoding='utf8') as h: w = csv.writer(h); w.writerow(H); w.writerows(R)
import collections
c = collections.Counter((r[0], r[1], r[4]) for r in info); s = collections.Counter((r[1], r[2], r[5]) for r in rows)
for k in sorted(c): print(k, c[k], s[k])
print(len(rows), hashlib.sha256(open('data/health_sentences.csv','rb').read()).hexdigest())
