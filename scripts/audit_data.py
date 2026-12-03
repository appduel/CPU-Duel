"""Generate honest coverage; missing OEM data is never estimated."""
from pathlib import Path
from datetime import datetime,timezone
import json
ROOT=Path(__file__).resolve().parents[1]
db=json.loads((ROOT/'data/cpus.json').read_text());feed=json.loads((ROOT/'data/prices.json').read_text())
rows=[]
for c in db['cpus']:
    tests=[t for t in db['benchmarks'] if c['id'] in t['values']]
    rows.append({'id':c['id'],'name':c['name'],'brand':c['brand'],
     'games':sum(t['category']=='Gaming' for t in tests),
     'applications':sum(t['category']=='Productividad' and not t.get('publicSystems') for t in tests),
     'publicApplications':sum(t['category']=='Productividad' and bool(t.get('publicSystems')) for t in tests),
     'igpu':sum(t['category']=='Gráficos integrados' for t in tests)+sum(o['cpu']==c['id'] for o in db.get('igpuGameObservations',[])),
     'synthetic':sum(t['category'] in ['Cálculo CPU','Rendimiento general','Gaming sintético'] for t in tests),
     'videos':sum(c['id'] in v['cpus'] for v in db['videos']),
     'countriesWithPrice':[country for country in feed['countries'] if any(o['cpu']==c['id'] and o['country']==country and o['status']!='out_of_stock' for o in feed['offers'])],
     'measuredHighLoad':bool(c.get('highLoad'))})
report={'catalogueDate':db['updated'],'models':len(rows),'benchmarkRecords':len(db['benchmarks']),
 'numericResults':sum(len(t['values']) for t in db['benchmarks']), 'manufacturerRelativeRecords':sum(bool(t.get('relative')) for t in db['benchmarks']), 'manufacturerRelativeValues':sum(len(t['values']) for t in db['benchmarks'] if t.get('relative')), 'salesDocuments':len(db.get('salesDocuments',[])), 'sources':len(db['sources']),'videos':len(db['videos']),
 'modelsWithGames':sum(r['games']>0 for r in rows),'modelsWithLabApplications':sum(r['applications']>0 for r in rows),
 'modelsWithoutBenchmarks':[r['id'] for r in rows if not any([r['games'],r['applications'],r['publicApplications'],r['igpu'],r['synthetic']])],
 'modelsWithoutVideo':[r['id'] for r in rows if r['videos']==0], 'coverage':rows}
(ROOT/'data/coverage.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
counts={country:{'offers':sum(o['country']==country and o['status']!='out_of_stock' for o in feed['offers']),
 'models':len({o['cpu'] for o in feed['offers'] if o['country']==country and o['status']!='out_of_stock'})} for country in feed['countries']}
(ROOT/'docs/price-coverage.json').write_text(json.dumps({'updated':feed['updated'],'countries':counts},ensure_ascii=False,indent=2)+'\n')
text=f'''# Cobertura de CPU Duel v1.0

Catálogo: {db['updated']}. {len(rows)} modelos, {len(db['benchmarks'])} pruebas y {report['numericResults']} resultados numéricos. {len(db['sources'])} fuentes y {len(db['videos'])} videos.

{report['manufacturerRelativeRecords']} registros ({report['manufacturerRelativeValues']} valores) son índices relativos del fabricante, no FPS ni puntajes brutos. Hay {report['salesDocuments']} documentos de venta con páginas disponibles sin conexión.

Los contadores son registros disponibles, no certifican que todos los pares compartan el mismo laboratorio. Un FPS con GPU dedicada no representa los gráficos integrados. Los resultados comunitarios individuales no generan porcentajes comparativos.

## Límites verificables

- {report['modelsWithGames']} modelos tienen juegos medidos; {report['modelsWithLabApplications']} tienen aplicaciones de laboratorio.
- {len(report['modelsWithoutBenchmarks'])} variantes no tienen una medición pública verificada en esta base. Conservan su ficha oficial; no heredan cifras de otra variante.
- {len(report['modelsWithoutVideo'])} modelos no tienen video exacto verificado. La app ofrece una búsqueda del modelo, identificada como búsqueda.
- No se incorporó Assassin’s Creed Shadows de Mogalabo por una configuración publicada incompatible (DLSS con Radeon), ni su promedio mixto con cuadros generados.
- Los nuevos registros Notebookcheck tienen límites de potencia desactivados. Se indica en cada medición.
- Los nuevos resultados de Blender Open Data son envíos individuales con versión y sistema, consultados mediante el índice de la ficha oficial.

## Cobertura por modelo

| Modelo | Juegos | Apps de laboratorio | Apps públicas | iGPU | Sintéticas | Videos | Países con precio |
|---|---:|---:|---:|---:|---:|---:|---|
'''
for r in rows:text+='| '+r['name']+' | '+' | '.join(str(r[k]) for k in ['games','applications','publicApplications','igpu','synthetic','videos'])+' | '+(', '.join(r['countriesWithPrice']) or 'Sin oferta verificada')+' |\n'
(ROOT/'docs/coverage.md').write_text(text)
print(json.dumps({k:v for k,v in report.items() if k!='coverage'},ensure_ascii=False))
