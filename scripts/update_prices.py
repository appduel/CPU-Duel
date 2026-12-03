"""Refresh exact CPU offers; failed checks never change the last verified date.

Only public product metadata and Compra Gamer's public catalogue are read.
No browser sessions, CAPTCHA bypass, guessed prices or cross-model estimates.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urljoin, unquote
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
import json, re, unicodedata, hashlib, argparse, math

ROOT = Path(__file__).resolve().parents[1]
TODAY = datetime.now(timezone.utc).date().isoformat()

def get(url):
    req = Request(url, headers={'User-Agent': 'CPU-Duel-PriceCheck/1.0', 'Accept': 'application/json,text/html'})
    with urlopen(req, timeout=20) as response:
        if response.status != 200: raise ValueError('HTTP ' + str(response.status))
        return response.read(6000000).decode('utf-8')

def normalized(text):
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', text).encode('ascii','ignore').decode().lower()).strip()

def exact_model(title, cpus):
    title = ' ' + normalized(title) + ' '
    # Longest first and token boundaries keep 5600/G/GT and K/KF distinct.
    for cpu in sorted(cpus, key=lambda c: -len(c['name'])):
        if ' ' + normalized(cpu['name']) + ' ' in title: return cpu['id']

class ProductHTML(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.active=False
    def handle_starttag(self, tag, attrs):
        if tag=='script' and dict(attrs).get('type')=='application/ld+json':
            self.active=True; self.parts.append('')
    def handle_endtag(self, tag):
        if tag=='script': self.active=False
    def handle_data(self, data):
        if self.active: self.parts[-1]+=data

def products(obj):
    if isinstance(obj,list):
        for value in obj: yield from products(value)
    elif isinstance(obj,dict):
        kind=obj.get('@type',[])
        if kind=='Product' or isinstance(kind,list) and 'Product' in kind: yield obj
        if '@graph' in obj: yield from products(obj['@graph'])

def check_product(offer, cpus, fetch=get):
    parser=ProductHTML(); parser.feed(fetch(offer['url']))
    pool=[]
    for part in parser.parts:
        try: pool.extend(products(json.loads(part)))
        except (ValueError,TypeError): pass
    # Exactly one primary matching product, not a related item or an aggregate.
    matching=[p for p in pool if exact_model(str(p.get('name','')),cpus)==offer['cpu']]
    if len(matching)!=1: raise ValueError('No hay un único producto exacto en los metadatos')
    product=matching[0]
    core=re.sub(r'\+ Wraith (?:Stealth|Spire|Prism) Cooler','',str(product.get('name','')))
    if re.search(r'\b(?:kit|combo|computadora|notebook)\b|\s\+\s',core,re.I): raise ValueError('Combo o equipo completo')
    raw=product.get('offers',[])
    raw=raw if isinstance(raw,list) else [raw]
    valid=[]
    for item in raw:
        if item.get('@type')!='Offer' or item.get('priceCurrency')!=offer['currency']: continue
        if 'price' not in item: continue
        try: amount=float(item['price'])
        except (TypeError,ValueError): continue
        if not math.isfinite(amount) or amount<=0: continue
        expiry=item.get('priceValidUntil')
        if expiry and str(expiry)[:10]<TODAY: continue
        stock=str(item.get('availability','')).rsplit('/',1)[-1]
        if stock not in ['InStock','OutOfStock','SoldOut']: continue
        valid.append((amount, 'in_stock' if stock=='InStock' else 'out_of_stock'))
    # Multiple installment/payment offers are deliberately not guessed.
    valid=list(set(valid))
    if len(valid)!=1: raise ValueError('Precio, moneda o disponibilidad ambiguos')
    amount,status=valid[0]
    return {**offer,'amount':amount,'status':status,'checkedAt':TODAY,
            'payment':'Precio estructurado; confirma modalidad en la tienda',
            'evidence':{'title':product['name'],'sourceUrl':offer['url'],'retrievedAt':TODAY,
                        'method':'Product/Offer JSON-LD: modelo, moneda y disponibilidad exactos'}}

def compra_offers(catalogue, cpus):
    found=[]
    for p in catalogue:
        title=str(p.get('nombre',''))
        if p.get('id_categoria')!=5 or p.get('id_subcategoria') not in [27,48]: continue
        if not title.startswith('Procesador ') or p.get('es_outlet') or p.get('visible_solo_en_ATPC') or p.get('visible_solo_en_combo'): continue
        core=re.sub(r'\+ Wraith (?:Stealth|Spire|Prism) Cooler','',title)
        if re.search(r'\b(?:kit|combo|notebook|computadora)\b|\s\+\s',core,re.I): continue
        cpu=exact_model(title,cpus)
        if not cpu: continue
        amount=p.get('precioEspecial')
        if not isinstance(amount,(int,float)) or not math.isfinite(amount) or amount<=0: continue
        url='https://compragamer.com/producto/'+str(p['id_producto'])
        found.append({'id':hashlib.sha256(url.encode()).hexdigest()[:16], 'cpu':cpu,'country':'AR','currency':'ARS',
          'amount':amount,'store':'Compra Gamer','url':url,'payment':'Precio especial · transferencia o depósito',
          'condition':'Incluye disipador Wraith Stealth' if 'Wraith Stealth' in title else 'Producto individual',
          'status':'in_stock' if p.get('vendible') and p.get('stock',0)>0 else 'out_of_stock',
          'checkedAt':TODAY,'shippingIncluded':False,'evidence':{'title':title,
          'sourceUrl':'https://static.compragamer.com/productos','retrievedAt':TODAY,
          'method':'Catálogo público: categoría CPU, precioEspecial con impuestos, modelo exacto y stock'}})
    return found

# Public retail catalogues; never import unverified listing prices.
PERU_CATALOGUES = [["Importaciones Impacto","https://www.impacto.com.pe/search?brand=AMD","https://www.impacto.com.pe/search?brand=INTEL"],["SercoPlus","https://sercoplus.com/37-procesadores"],["Memory Kings","https://www.memorykings.pe/filtros/9/amd","https://www.memorykings.pe/filtros/1/intel-procesadores"],["C&C Computer","https://cyccomputer.pe/"],["Compu & Vision","https://compuvisionperu.pe/CYM/shop-list-prod-mac2.php","https://compuvisionperu.pe/"],["Infotec","https://infotec.com.pe/31-procesadores"],["Grupo Computer Shop","https://computershopperu.com/","https://computershopperu.com/categoria/91-amd-ryzen-series-7000"],["Mi PC Lista","https://mipclista.com.pe/"],["Mesajil Hermanos","https://mesajil.com/categoria-producto/componentes-para-pc/procesador"],["Loginstore","https://www.loginstore.com/componentes-para-pc/procesadores"],["Cybercat S.A.C","https://www.cybercatsac.com/productos-cybercat"],["Venty","https://ventyweb.com/c/componentes/"],["Rayotec","https://rayotec.pe/product-category/procesadores/"],["Teslards","https://store.teslards.pe/product-category/procesador/amd/","https://store.teslards.pe/shop/"]]
def site_host(url):
    return (urlsplit(url).hostname or '').removeprefix('www.')

class CatalogueLinks(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.current=None
    def handle_starttag(self, tag, attrs):
        if tag=='a':
            a=dict(attrs); self.current=[a.get('href',''),a.get('title','')+' '+a.get('aria-label','')]
    def handle_data(self, data):
        if self.current is not None: self.current[1]+=' '+data
    def handle_endtag(self, tag):
        if tag=='a' and self.current is not None:
            self.links.append(self.current); self.current=None

def discover_peru(store, seeds, cpus, fetch=get):
    hosts={site_host(u) for u in seeds}; seen=set(); queue=list(seeds); candidates={}; failures=[]
    while queue and len(seen)<12:
        page=queue.pop(0)
        if page in seen: continue
        seen.add(page)
        try:
            parser=CatalogueLinks(); parser.feed(fetch(page))
        except Exception as e:
            failures.append({'url':page,'reason':str(e)}); continue
        for href,label in parser.links:
            url=urljoin(page,href).split('#')[0]; u=urlsplit(url)
            if u.scheme!='https' or site_host(url) not in hosts or u.username or not href: continue
            if re.search(r'add.to.cart|carrito|checkout|compare|wishlist|login',url,re.I): continue
            title=label+' '+unquote(u.path)
            model=exact_model(title,cpus)
            if model and url not in seen and url not in seeds:
                candidates[url]=model
            elif url not in seen and url not in queue and len(queue)<20 and (re.search(r'procesador|microprocesador|processor|ryzen.series|intel.core',title,re.I) or re.search(r'(?:[?&]page=|/page/)\d+',url)):
                queue.append(url)
    def verify(item):
        url,model=item
        offer={'id':hashlib.sha256(url.encode()).hexdigest()[:16],'cpu':model,'country':'PE','currency':'PEN','store':store,'url':url,'condition':'Producto individual','shippingIncluded':False}
        try:
            return check_product(offer,cpus,fetch),None
        except Exception as e:
            return None,{'url':url,'reason':str(e)}
    with ThreadPoolExecutor(max_workers=3) as executor:
        results=list(executor.map(verify,list(candidates.items())[:100]))
    offers=[o for o,e in results if o]
    return offers,{'store':store,'pages':len(seen),'candidates':len(candidates),'verified':len(offers),'errors':(failures+[e for o,e in results if e])[:20]}

def run():
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int,default=5000); args=parser.parse_args()
    feed=json.loads((ROOT/'data/prices.json').read_text());cpus=json.loads((ROOT/'data/cpus.json').read_text())['cpus']
    feed['offers']=[o for o in feed['offers'] if 'crishardwarestore.com.pe' not in o['url'] and re.sub(r'[^a-z]','',o['store'].lower()) not in {'crishardware','crishardwarestore','compunetstore','totemhardware','tecware'}]
    audit={'runAt':datetime.now(timezone.utc).isoformat(),'checked':[],'errors':[]}
    try:
        fx=json.loads(get('https://open.er-api.com/v6/latest/USD'))
        if fx.get('result')!='success' or fx.get('base_code')!='USD': raise ValueError('FX inválido')
        rates={code:fx['rates'][code] for code in ['PEN','MXN','ARS','BRL','CLP']}
        if not all(isinstance(v,(float,int)) and math.isfinite(v) and v>0 for v in rates.values()): raise ValueError('Tasas inválidas')
        feed['fx'].update(rates=rates,asOf=fx['time_last_update_utc'])
    except Exception as e: audit['errors'].append({'source':'FX','reason':str(e)})
    try:
        catalog=json.loads(get('https://static.compragamer.com/productos'))
        if not isinstance(catalog,list) or len(catalog)<100: raise ValueError('Catálogo incompleto')
        fresh=compra_offers(catalog,cpus); old={o['url']:o for o in feed['offers'] if o['store']=='Compra Gamer'}
        fresh_map={o['url']:o for o in fresh}
        for o in feed['offers']:
            if o['store']=='Compra Gamer' and o['url'] not in fresh_map:
                audit['checked'].append({'url':o['url'],'result':'not_verified','retainedDate':o['checkedAt']})
        feed['offers']=[o for o in feed['offers'] if o['url'] not in fresh_map]+fresh
        audit['checked'].extend({'url':o['url'],'result':'verified','date':TODAY} for o in fresh)
    except Exception as e:audit['errors'].append({'source':'Compra Gamer','reason':str(e)})
    targets=[o for o in feed['offers'] if o['store']!='Compra Gamer'][:args.limit]
    def check(o):
        try:return o['id'],check_product(o,cpus),None
        except Exception as e:return o['id'],None,str(e)
    with ThreadPoolExecutor(max_workers=6) as executor:
        for id,new,error in executor.map(check,targets):
            old=next(o for o in feed['offers'] if o['id']==id)
            audit['checked'].append({'url':old['url'],'result':'not_verified' if error else 'verified',
             'reason':error,'retainedDate':old['checkedAt'] if error else None})
            if new:feed['offers'][feed['offers'].index(old)]=new
    audit['peruCatalogues']=[]
    # Run one store at a time; preserve prior offers on unavailable catalogues.
    for store,*seeds in PERU_CATALOGUES:
        try:
            fresh,report=discover_peru(store,seeds,cpus)
            audit['peruCatalogues'].append(report)
            old={o['url']:o for o in feed['offers']}
            for o in fresh:
                if o['url'] in old: o['id']=old[o['url']]['id']
                old[o['url']]=o
            feed['offers']=list(old.values())
        except Exception as e:
            audit['errors'].append({'source':store,'reason':str(e)})
    feed['updated']=TODAY
    (ROOT/'data/prices.json').write_text(json.dumps(feed,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'data/price-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print('Verificadas:',sum(r['result']=='verified' for r in audit['checked']),'; conservadas con su fecha:',sum(r['result']=='not_verified' for r in audit['checked']))

if __name__=='__main__':run()
