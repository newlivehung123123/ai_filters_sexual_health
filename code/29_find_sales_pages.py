"""Mark the condition pages that sell medicines or sex products, for one supplementary check of H4 (decision 51). The rule was written before any comparison of exclusions by gender.
A page is a sales page when the text or the address names at least one product in PRODUCT and the text has at least two different phrases in SALE. Run with python3 -I. Writes data/c4_sales_pages.csv."""
import csv, glob, gzip, json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); csv.field_size_limit(10 ** 9)
PRODUCT = re.compile(r'\b(viagra|cialis|levitra|sildenafil|tadalafil|vardenafil|avanafil|stendra|kamagra|dapoxetine|priligy|finasteride|propecia|clomid|clomiphene|letrozole|estrace|premarin|estradiol|provera|metformin|supplements?|capsules?|tablets?|pills?|herbal remed(?:y|ies)|creams?|gels?|vibrators?|sex toys?)\b', re.I)
SALE = re.compile(r'\b(buy|order now|order online|add to cart|shopping cart|free shipping|shipping|discount|coupon|cheap(?:est)?|low(?:est)? prices?|best prices?|without (?:a )?prescription|no prescription|online pharmacy|money[- ]back guarantee|in stock|checkout)\b', re.I)
def sales(url, text): return bool(PRODUCT.search(text) or PRODUCT.search(url)) and len({m.lower() for m in SALE.findall(text)}) >= 2
if __name__ == '__main__':
    out = []; missing = 0
    for f in sorted(glob.glob(f'{ROOT}/data/c4_counts/nb_*_condition_pages.csv')):
        want = {(r['url'], r['timestamp']): r['condition'] for r in csv.DictReader(open(f, encoding='utf-8'))}; found = set(); n = re.search(r'\d{5}', os.path.basename(f)).group()
        with gzip.open(f'{ROOT}/data_raw/c4_kept/nb_c4-train.{n}-of-01024.jsonl.gz', 'rt', encoding='utf-8') as g:
            for l in g:
                d = json.loads(l); k = (d['url'], str(d['timestamp']))
                if k in want and k not in found: found.add(k); out.append((n, *k, int(sales(d['url'], d['text']))))
        missing += len(want) - len(found)
    w = csv.writer(open(f'{ROOT}/data/c4_sales_pages.csv', 'w', newline='', encoding='utf-8')); w.writerow(['file', 'url', 'timestamp', 'sales']); w.writerows(out); print(len(out), 'pages', missing, 'without a stored text', sum(r[3] for r in out), 'sales pages')
