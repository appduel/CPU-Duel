from pathlib import Path
from urllib.parse import urlsplit
import json,re,math
ROOT=Path(__file__).resolve().parents[1]
db=json.loads((ROOT/'data/cpus.json').read_text());feed=json.loads((ROOT/'data/prices.json').read_text());h=(ROOT/'index.html').read_text();ids={c['id'] for c in db['cpus']};currencies={'PE':'PEN','MX':'MXN','AR':'ARS','BR':'BRL','CL':'CLP'}
assert len(ids)==len(db['cpus'])==126
sourceids={s['id'] for s in db['sources']}
for test in db['benchmarks']:
 assert test['source'] in sourceids
 for id,value in test['values'].items():assert id in ids and math.isfinite(value) and value>0
 for id,value in test.get('minimumValues',{}).items():assert id in test['values'] and 0<value<=test['values'][id]
assert len({o['id'] for o in feed['offers']})==len(feed['offers'])
for offer in feed['offers']:
 assert offer['cpu'] in ids
 assert currencies[offer['country']]==offer['currency']
 assert math.isfinite(offer['amount']) and offer['amount']>0
 assert offer['status'] in ['in_stock','listed','out_of_stock']
 u=urlsplit(offer['url']);assert u.scheme=='https' and u.netloc and not u.username and not re.search(r'\s|rewritten summary',offer['url'])
 assert not re.search(r'\b(?:kit|combo|PC Slim|computadora|notebook)\b|\s\+\s',re.sub(r'\+ Wraith (?:Stealth|Spire|Prism) Cooler','',offer['evidence'].get('title','')),re.I)
 rate=feed['fx']['rates'][offer['currency']];assert math.isfinite(rate) and rate>0 and math.isfinite(offer['amount']/rate)
for element,data in [('cpu-database',db),('cpu-prices',feed)]:
 m=re.search(r'<script id="'+element+r'" type="application/json">(.*?)</script>',h,re.S);assert m and json.loads(m[1])==data,'Embedded data differs from '+element
for path in set(re.findall(r'assets/processors/[a-f0-9]+\.[a-z]+',h)):assert (ROOT/path).is_file(),path
assert not re.search(r'<(?:button|a)[^>]*>[^<]*(?:descargar|exportar|modificar)[^<]*JSON',h,re.I)
print('PASS: catalog, sources, numeric values, minimum FPS, exact-model offers, currencies, URLs, no kits, FX, embedded data, images and no JSON export UI.')
