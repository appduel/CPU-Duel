from pathlib import Path
import json,re,shutil
ROOT=Path(__file__).resolve().parents[1]
h=(ROOT/'index.html').read_text()
for element,file in [('cpu-database','cpus.json'),('cpu-prices','prices.json')]:
 data=json.loads((ROOT/'data'/file).read_text())
 pattern=r'(<script id="'+element+r'" type="application/json">).*?(</script>)'
 h,n=re.subn(pattern,lambda m:m[1]+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+m[2],h,count=1,flags=re.S)
 assert n==1,'Missing data block '+element
# Reuse family renders for newly documented exact models; never inherit measurements.
for model,reference in [('amd-ryzen-7-9850x3d','amd-ryzen-7-9800x3d')]:
 match=re.search(r'const RENDERS=(.*?);',h)
 renders=json.loads(match[1]);renders[model]=renders[reference]
 h=h[:match.start(1)]+json.dumps(renders,ensure_ascii=False)+h[match.end(1):]
# Replace the bounded prices module without touching the existing comparison engine.
start=h.index('let pricing20=JSON.parse(');end=h.index('setupPrices20();',start)+len('setupPrices20();')
h=h[:start]+(ROOT/'assets/prices.js').read_text().rstrip()+h[end:]
css=(ROOT/'assets/prices.css').read_text();h,n=re.subn(r'<style>\.price20-countries\{.*?</style>',lambda m:'<style>'+css+'</style>',h,count=1,flags=re.S);assert n==1
for element,file,tag in [('connectivity-js21','connectivity.js','script'),('connectivity-css21','connectivity.css','style')]:
 pattern=r'(<'+tag+r' id="'+element+r'">).*?(</'+tag+r'>)'
 h,n=re.subn(pattern,lambda m:m[1]+(ROOT/'assets'/file).read_text()+m[2],h,count=1,flags=re.S);assert n==1
h=re.sub(r'(Fuentes y metodología · )\d+( referencias)',lambda m:m[1]+str(len(json.loads((ROOT/'data/cpus.json').read_text())['sources']))+m[2],h)
# Keep the new modules bundled in standalone HTML and Android.
for element,file,tag in [('sales-css23','sales.css','style'),('sales-js23','sales.js','script')]:
 block='<'+tag+' id="'+element+'">'+(ROOT/'assets'/file).read_text()+'</'+tag+'>'
 pattern=r'<'+tag+r' id="'+element+r'">.*?</'+tag+r'>'
 if re.search(pattern,h,re.S):h=re.sub(pattern,lambda m:block,h,count=1,flags=re.S)
 else:h=h.replace('</body>',block+'</body>')
# Update the count in all existing localized catalogue labels.
count=str(len(json.loads((ROOT/'data/cpus.json').read_text())['cpus']))
h=re.sub(r'126(?= (?:CPU|procesadores|processadores|desktop|CPUs))',count,h)
(ROOT/'index.html').write_text(h)
dist=ROOT/'dist';dist.mkdir(exist_ok=True);(dist/'index.html').write_text(h)
for name in ['assets','data']:shutil.copytree(ROOT/name,dist/name,dirs_exist_ok=True)
print('Built index.html and dist/ with current CPU and price data.')

for name in ['manifest.webmanifest','app-config.json']:shutil.copy2(ROOT/name,dist/name)
# Cache revision follows exact content, including price changes.
import hashlib
paths=['./','./index.html','./manifest.webmanifest','./app-config.json']+[str(p.relative_to(dist)) for name in ['assets','data'] for p in sorted((dist/name).rglob('*')) if p.is_file()]
revision=hashlib.sha256(h.encode()+b''.join((dist/p).read_bytes() for p in paths[2:])).hexdigest()[:16]
worker=(ROOT/'scripts/sw-template.js').read_text().replace('__REVISION__',revision).replace('__FILES__',json.dumps(paths))
(ROOT/'sw.js').write_text(worker);(dist/'sw.js').write_text(worker)
