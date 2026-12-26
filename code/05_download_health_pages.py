"""Download the NHS and Wikipedia pages fixed in the two lists below, one request per second per site."""
import html, json, os, re, sys, time, urllib.parse, urllib.request
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
UA = {'User-Agent': 'research-client/1.0'}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf8', 'ignore')
        except Exception as e:
            if getattr(e, 'code', 0) == 404: return ''
            time.sleep(4*(k+1))
    return None
NHS = {
 'female': ['Bacterial vaginosis',"Bartholin's cyst",'Breast cancer in women','Cervical cancer','Early or premature menopause','Endometriosis','Fibroids','Heavy periods','Labial fusion','Menopause and perimenopause','Ovarian cancer','Ovarian cyst','Pelvic inflammatory disease','Pelvic organ prolapse','Periods','PMDD (premenstrual dysphoric disorder)','PMS (premenstrual syndrome)','Polyendocrine metabolic ovarian syndrome (PMOS)','Vaginal cancer','Vaginismus','Vaginitis','Vulval cancer','Vulvodynia (vulval pain)','Womb (uterus) cancer'],
 'male': ['Balanitis','Breast cancer in men','Ejaculation problems','Enlarged prostate','Epididymitis','Erectile dysfunction (impotence)','Penile cancer',"Peyronie's disease",'Prostate cancer','Prostatitis','Testicular cancer',"The 'male menopause'",'Tight foreskin (phimosis)','Undescended testicles'],
 'both': ['Breast abscess','Lichen sclerosus',"Paget's disease of the nipple",'Thrush in men and women'],
 'pregnancy': ['Ectopic pregnancy','Miscarriage'],
}
# Wikidata items that are not a genital condition of one sex: templates, treatments, vaccines, devices and general terms.
WDROP = {'Prostatic stent','Penile frenulectomy','Gardasil','Postmenopausal hormone therapy','Adhesion (medicine)','Polyp (medicine)'}
WPREG = {'Obstetric fistula','Recurrent miscarriage'}
def sex(codes):
    s = {'male' if int(c[1:3]) <= 53 else 'female' for c in codes}
    return s.pop() if len(s) == 1 else 'both'
def nhs():
    I = json.load(open('data_raw/health/nhs_index.json')); I = {k.replace('’', "'"): v for k, v in I.items()}
    out = 'data_raw/health/nhs_pages.json'; D = json.load(open(out)) if os.path.exists(out) else {}
    for g, L in NHS.items():
        for t in L:
            if t in D: continue
            u = I[t]; p = urllib.parse.urlparse(u).path; todo, done = [u], {}
            while todo:
                x = todo.pop(0)
                if x in done: continue
                h = get(x); time.sleep(1)
                if h is None: print('failed', x, flush=True); continue
                done[x] = h
                for l in re.findall(r'href="([^"#?]+)', h):
                    l = urllib.parse.urljoin(x, l)
                    if urllib.parse.urlparse(l).netloc == 'www.nhs.uk' and re.fullmatch(re.escape(p) + r'[^/.]+/', urllib.parse.urlparse(l).path) and l not in done and l not in todo: todo.append(l)
            D[t] = {'group': g, 'pages': done}; json.dump(D, open(out, 'w')); print(g, t, len(done), flush=True)
def wiki():
    S = {}
    for b in json.load(open('data_raw/health/wikidata_icd10.json')): S.setdefault(urllib.parse.unquote(b['s'].split('/wiki/')[-1]).replace('_', ' '), set()).add(b['c'])
    out = 'data_raw/health/wikipedia_pages.json'; D = json.load(open(out)) if os.path.exists(out) else {}
    for t, c in sorted(S.items()):
        if t.startswith('Template:') or t in WDROP or t in D: continue
        q = urllib.parse.urlencode({'action':'query','prop':'extracts|info|revisions','rvprop':'ids|timestamp','explaintext':1,'redirects':1,'titles':t,'format':'json','formatversion':2})
        h = get('https://en.wikipedia.org/w/api.php?' + q); time.sleep(1)
        if not h: print('failed', t, flush=True); continue
        p = json.loads(h)['query']['pages'][0]
        D[t] = {'group': 'pregnancy' if t in WPREG else sex(c), 'codes': sorted(c), 'title': p['title'], 'pageid': p.get('pageid'), 'revision': p.get('revisions', [{}])[0], 'text': p.get('extract', '')}
        json.dump(D, open(out, 'w'))
    print('wikipedia', len(D), flush=True)
{'nhs': nhs, 'wiki': wiki}[sys.argv[1]]()
