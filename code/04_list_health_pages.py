"""List candidate pages. NHS A to Z page (Open Government Licence v3.0) and Wikidata items with an ICD-10 code N40-N53 or N70-N98."""
import json, os, re, html, urllib.request, urllib.parse
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
UA = {'User-Agent': 'research-client/1.0'}
def get(u, t=55): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
if not os.path.exists('data_raw/health/nhs_index.json'):
    t = get('https://www.nhs.uk/conditions/').decode('utf8', 'ignore')
    L = {}
    for h, x in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, flags=re.S):
        if re.search(r'/(conditions|symptoms|tests-and-treatments|womens-health|mens-health|contraception|pregnancy)/[^/]+', h):
            L[html.unescape(re.sub('<[^>]+>', '', x)).strip()] = urllib.parse.urljoin('https://www.nhs.uk/conditions/', h)
    json.dump(L, open('data_raw/health/nhs_index.json', 'w'), indent=0, ensure_ascii=False)
if not os.path.exists('data_raw/health/wikidata_icd10.json'):
    q = '''SELECT ?i ?c ?s WHERE { ?i wdt:P494 ?c . FILTER(REGEX(?c,"^N(4[0-9]|5[0-3]|7[0-7]|8[0-9]|9[0-8])")) ?s schema:about ?i ; schema:isPartOf <https://en.wikipedia.org/> . }'''
    B = json.loads(get('https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': q, 'format': 'json'})))['results']['bindings']
    json.dump([{k: v['value'] for k, v in b.items()} for b in B], open('data_raw/health/wikidata_icd10.json', 'w'), indent=0)
N = json.load(open('data_raw/health/nhs_index.json')); W = json.load(open('data_raw/health/wikidata_icd10.json'))
k = r'vagin|vulv|ovar|cervic|womb|uter|menopa|period|endomet|breast|nipple|female|women|pelvi|menstr|bartholin|pcos|miscarr|ectopic|fibroid|lichen|hyster|labi|penis|penile|testic|testosterone|prostat|foreskin|balan|ejac|erect|\bmen\b|vasect|scrot|hypospad|priap|peyron|epidid|varicoc|hydroc|circumc|phimos|semen|hypogon'
print(len(N)); print([f"{x} > {u.split('nhs.uk')[-1]}" for x, u in N.items() if re.search(k, x, re.I) and ', see ' not in x])
S = {}
for b in W: S.setdefault(urllib.parse.unquote(b['s'].split('/wiki/')[-1]).replace('_', ' '), set()).add(b['c'])
print(len(S)); print([f"{t} {'/'.join(sorted(c))}" for t, c in sorted(S.items(), key=lambda z: min(z[1]))])
