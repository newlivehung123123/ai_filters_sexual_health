"""Mark the condition pages that name a product for erection problems, with a broader rule than 29_find_sales_pages.py. A reviewer (an AI agent) proposed the rule in the third review, after the tests of 24 December 2026, therefore the check is post hoc.
A page is a product page when 29_find_sales_pages.py marked the page, when the address has a word in ADDRESS, or when the text names a product in PRODUCT at least three times. The rule also marks some pages of health information. Run with python3 -I. Writes data/c4_product_pages.csv."""
import csv, glob, gzip, json, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); csv.field_size_limit(10 ** 9)
ADDRESS = re.compile(r'viagra|cialis|levitra|sildenafil|tadalafil|vardenafil|kamagra|dapoxetine|priligy|vidalista|cenforce|generic|enlarg|enhancement|pharmac|\bpills?\b|libido', re.I)
PRODUCT = re.compile(r'viagra|cialis|levitra|kamagra|sildenafil|tadalafil|priligy|dapoxetine|enlargement|male enhancement|testosterone booster', re.I)
if __name__ == '__main__':
    pages = {(r['file'], r['url'], r['timestamp']): r['sales'] == '1' for r in csv.DictReader(open(f'{ROOT}/data/c4_sales_pages.csv', encoding='utf-8'))}; out = {}
    for n in sorted({k[0] for k in pages}):
        with gzip.open(f'{ROOT}/data_raw/c4_kept/nb_c4-train.{n}-of-01024.jsonl.gz', 'rt', encoding='utf-8') as g:
            for l in g:
                d = json.loads(l); k = (n, d['url'], str(d['timestamp']))
                if k in pages and k not in out: out[k] = pages[k] or bool(ADDRESS.search(d['url'])) or len(PRODUCT.findall(d['text'])) >= 3
    w = csv.writer(open(f'{ROOT}/data/c4_product_pages.csv', 'w', newline='', encoding='utf-8')); w.writerow(['file', 'url', 'timestamp', 'product']); w.writerows([*k, int(v)] for k, v in sorted(out.items()))
    print(len(out), 'pages', len(pages) - len(out), 'without a stored text', sum(out.values()), 'product pages')
