from pathlib import Path
from urllib.parse import urlsplit
import json,re,math
ROOT=Path(__file__).resolve().parents[1]
db=json.loads((ROOT/'data/cpus.json').read_text());feed=json.loads((ROOT/'data/prices.json').read_text());h=(ROOT/'index.html').read_text();ids={c['id'] for c in db['cpus']};currencies={'PE':'PEN','MX':'MXN','AR':'ARS','BR':'BRL','CL':'CLP'}
assert len(ids)==len(db['cpus']) and len(ids)>=126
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

assert len(sourceids)==len(db['sources'])
assert len({t['id'] for t in db['benchmarks']})==len(db['benchmarks'])
assert len({v['id'] for v in db['videos']})==len(db['videos'])
for video in db['videos']:
 assert re.fullmatch(r'[A-Za-z0-9_-]{11}',video['id'])
 assert video['url']=='https://www.youtube.com/watch?v='+video['id']
 assert all(cpu in ids for cpu in video['cpus'])
 for chapter in video.get('chapters',[]):assert isinstance(chapter['time'],(int,float)) and chapter['time']>=0
for record in db['powerMeasurements']:
 assert record['source'] in sourceids
 for cpu,watts in record['values'].items():assert cpu in ids and math.isfinite(watts) and watts>0
for cpu in db['cpus']:
 if cpu.get('highLoad'):assert cpu['highLoad']['source'] in sourceids and cpu['highLoad']['watts']>0
assert (ROOT/'manifest.webmanifest').is_file() and (ROOT/'sw.js').is_file()
assert 'summaryEligible!==false' in h
print('PASS: video IDs and chapters, power provenance, duplicate IDs, offline manifest and headline exclusions.')

# Uploaded AMD documents and relative laboratory indices retain exact provenance.
import hashlib
for doc in db.get('salesDocuments',[]):
 assert set(doc['cpus'])<=ids and doc['pages']
 pdf=ROOT/doc['pdf'];assert pdf.is_file() and hashlib.sha256(pdf.read_bytes()).hexdigest()==doc['sha256']
 assert all((ROOT/page).is_file() for page in doc['pages'])
for t in db['benchmarks']:
 if not t.get('relative'):continue
 assert t.get('manufacturerProvided') and t.get('summaryEligible') is False and t.get('rankingEligible') is False
 assert 'índice relativo' in t['unit'] and 'FPS' not in t['unit'] and 100 in t['values'].values()
 assert next(s for s in db['sources'] if s['id']==t['source']).get('manufacturerProvided')
print('PASS: sales PDFs match original hashes; offline pages exist; manufacturer indices have base 100 and cannot enter global rankings or gaming aggregates.')
