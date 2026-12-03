"""Bundle the exact validated web build; no external image dependencies."""
from pathlib import Path
import json, shutil
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'android/app/src/main/assets'
target.mkdir(parents=True,exist_ok=True)
shutil.copy2(ROOT/'dist/index.html',target/'index.html')
for name in ['app-config.json','manifest.webmanifest']:
    shutil.copy2(ROOT/'dist'/name,target/name)
for name in ['assets','data']:
    shutil.copytree(ROOT/'dist'/name,target/name,dirs_exist_ok=True)
config=json.loads((ROOT/'app-config.json').read_text())
assert config['onlineUrl'].startswith('https://') and config['onlineUrl'].endswith('/')
from xml.sax.saxutils import escape
values=ROOT/'android/app/src/main/res/values';values.mkdir(parents=True,exist_ok=True)
(values/'strings.xml').write_text('<resources><string name="online_url">'+escape(config['onlineUrl'])+'</string></resources>')
print('Android assets prepared:',len(list(target.rglob('*'))),'entries, including catalogue and images.')
