"""Addresses of the published health pages in data/health_pages.csv, with the page and revision numbers of the Wikipedia articles. Reads the downloaded files in data_raw/health and writes data/health_page_addresses.csv."""
import csv, json, os, xml.etree.ElementTree as ET
from urllib.parse import quote
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = 'data_raw/health/'
P = {(r['source'], r['lang'], r['title']) for r in csv.DictReader(open('data/health_pages.csv', encoding='utf8'))}
P |= {(r['source'], r['lang'], r['title']) for r in csv.DictReader(open('data/health_sentences_two_pages.csv', encoding='utf8'))}
rows, topics, spanish = [], {}, {}
for _, e in ET.iterparse(D + 'mplus_topics_2026-12-18.xml'):
    if e.tag != 'health-topic': continue
    m = e.find('language-mapped-topic')
    if e.get('language') == 'English': topics[e.get('id')] = (e.get('title'), e.get('url'))
    elif m is not None: spanish[m.get('id')] = e.get('url')
    e.clear()
for i, (t, u) in topics.items():
    rows.append(['MedlinePlus', 'en', t, u, '', '', ''])
    if i in spanish: rows.append(['MedlinePlus', 'es', t, spanish[i], '', '', ''])
for t, v in json.load(open(D + 'nhs_pages.json')).items(): rows += [['NHS', 'en', t, u, '', '', ''] for u in v['pages']]
seen = set()
for v in json.load(open(D + 'wikipedia_pages.json')).values():
    if v['pageid'] in seen: continue
    seen.add(v['pageid']); r = v['revision']; rows.append(['Wikipedia', 'en', v['title'], f"https://en.wikipedia.org/w/index.php?title={quote(v['title'].replace(' ', '_'))}&oldid={r['revid']}", v['pageid'], r['revid'], r['timestamp']])
rows = sorted(r for r in rows if tuple(r[:3]) in P); missing = P - {tuple(r[:3]) for r in rows}
with open('data/health_page_addresses.csv', 'w', newline='', encoding='utf8') as h:
    w = csv.writer(h); w.writerow(['source', 'lang', 'title', 'address', 'wikipedia_page_id', 'wikipedia_revision_id', 'wikipedia_revision_time']); w.writerows(rows)
print(len(P), 'pages', len(rows), 'addresses', 'missing:', sorted(missing))
