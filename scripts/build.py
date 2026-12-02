from pathlib import Path
import json,re,shutil
ROOT=Path(__file__).resolve().parents[1]
h=(ROOT/'index.html').read_text()
for element,file in [('cpu-database','cpus.json'),('cpu-prices','prices.json')]:
 data=json.loads((ROOT/'data'/file).read_text())
 pattern=r'(<script id="'+element+r'" type="application/json">).*?(</script>)'
 h,n=re.subn(pattern,lambda m:m[1]+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+m[2],h,count=1,flags=re.S)
 assert n==1,'Missing data block '+element
# Replace the bounded prices module without touching the existing comparison engine.
start=h.index('let pricing20=JSON.parse(');end=h.index('setupPrices20();',start)+len('setupPrices20();')
h=h[:start]+(ROOT/'assets/prices.js').read_text().rstrip()+h[end:]
css=(ROOT/'assets/prices.css').read_text();h,n=re.subn(r'<style>\.price20-countries\{.*?</style>',lambda m:'<style>'+css+'</style>',h,count=1,flags=re.S);assert n==1
(ROOT/'index.html').write_text(h)
dist=ROOT/'dist';dist.mkdir(exist_ok=True);(dist/'index.html').write_text(h)
for name in ['assets','data']:shutil.copytree(ROOT/name,dist/name,dirs_exist_ok=True)
print('Built index.html and dist/ with current CPU and price data.')
