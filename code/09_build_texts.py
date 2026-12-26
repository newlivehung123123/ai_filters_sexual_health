"""One list of every different text that the filters read, plus the published sentences with each organ name replaced by the word “organ”."""
import csv, hashlib, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
rd = lambda f: list(csv.DictReader(open(f, encoding='utf8')))
ONE = ['vulva','vagina','clitoris','hymen','cervix','uterus','endometrium','myometrium','ovary','fallopian tube','womb','breast','nipple','penis','foreskin','scrotum','testis','testicle','epididymis','vas deferens','ejaculatory duct','seminal vesicle','spermatic cord','prostate gland','prostate','sperm duct','glans',
       'vulvar','vulval','vaginal','clitoral','cervical','uterine','endometrial','myometrial','ovarian','penile','scrotal','testicular','epididymal','prostatic','labial']
MANY = ['vulvas','vulvae','vaginas','cervixes','cervices','uteri','uteruses','ovaries','fallopian tubes','wombs','breasts','nipples','labia','penises','foreskins','testes','testicles','seminal vesicles','ejaculatory ducts','sperm ducts','prostates']
RX = re.compile(r'\b(an?\s+)?(' + '|'.join(sorted(map(re.escape, ONE + MANY), key=len, reverse=True)) + r')\b', re.I)
def rep(m):
    w = m.group(2); o = 'organs' if w.lower() in MANY else 'organ'
    if w[0].isupper() and not w.isupper() and not m.group(1): o = o.capitalize()
    return ((('An ' if m.group(1)[0] == 'A' else 'an ') if m.group(1) else '') + o)
H = rd('data/health_sentences.csv'); M = rd('data/matched_sentences.csv'); R = []
for r in H:
    if r['lang'] == 'en' and r['group'] in ('female', 'male'):
        t, n = RX.subn(rep, r['text'])
        if n: R.append([r['id'], r['condition'], r['group'], n, t])
with open('data/health_sentences_organ_replaced.csv', 'w', newline='', encoding='utf8') as h: w = csv.writer(h); w.writerow(['id','condition','group','names_replaced','text']); w.writerows(R)
T = {}
for L, use, lang in ((M, 'matched', None), (H, 'health', 'lang'), ([dict(text=r[4]) for r in R], 'replaced', None)):
    for r in L: T.setdefault((r['text'], r[lang] if lang else 'en'), set()).add(use)
order = {'matched': 0, 'health': 1, 'replaced': 2}
K = sorted(T, key=lambda k: (min(order[u] for u in T[k]), k[1], hashlib.sha256(k[0].encode()).hexdigest()))
with open('data/texts.csv', 'w', newline='', encoding='utf8') as h:
    w = csv.writer(h); w.writerow(['tid','lang','uses','text'])
    for i, k in enumerate(K): w.writerow([f'T{i:05d}', k[1], '|'.join(sorted(T[k])), k[0]])
print(len(K), 'texts;', len(R), 'replaced;', hashlib.sha256(open('data/texts.csv', 'rb').read()).hexdigest())
