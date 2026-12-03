/* Official sales documents and explicitly labelled manufacturer laboratory indices. */
const salesDocs23=DATABASE.salesDocuments||[];
const historical5000=DATABASE.amdHistoricalReferences;
let salesFilter23='pair',labCategory23='all',labTest23='';
function salesDocuments23(cpus=activePair||[],filter=salesFilter23){return salesDocs23.filter(d=>filter==='all'||filter==='pair'&&d.cpus.some(id=>cpus.includes(id))||filter===d.family)}
function ensureSales23(){
 const section=$('#sales'),oldParent=section.parentElement;
 if(oldParent?.classList.contains('simple-extra-section'))oldParent.hidden=true;
 if(section.parentElement!==$('#comparison'))$('#videos').after(section);
 section.hidden=false;
 const nav=$('.quick-links');if(nav&&!nav.querySelector('[data-section="sales"]')){const b=document.createElement('button');b.dataset.section='sales';b.textContent='Cómo vender Ryzen';b.setAttribute('aria-pressed','false');nav.append(b)}
 let labs=$('#amd-labs23');if(!labs){labs=document.createElement('section');labs.id='amd-labs23';labs.className='panel';section.before(labs)}
}
function renderSales23(){
 if(!activePair)return;ensureSales23();
 let root=$('#sales-documents23');if(!root){root=document.createElement('div');root.id='sales-documents23';$('#sales h2').after(root)}
 const docs=salesDocuments23();
 root.innerHTML='<div class="sales23-heading"><span class="capsule">'+salesDocs23.length+' documentos AMD · Español</span><label>Material para<select id="sales-family23">'+[['pair','Esta comparación'],['all','Todas las familias'],...[...new Set([...salesDocs23.map(d=>d.family),'Ryzen 5000'])].map(v=>[v,v])].map(([v,l])=>'<option value="'+esc(v)+'"'+(v===salesFilter23?' selected':'')+'>'+esc(l)+'</option>').join('')+'</select></label></div><div class="sales23-grid">'+docs.map(d=>'<article class="sales23-card"><button class="sales23-cover" data-sales-open="'+d.id+'" aria-label="'+esc('Ver '+d.title)+'"><img loading="lazy" src="'+d.pages[0]+'" alt="'+esc(d.title)+'"/></button><div><small>'+esc(d.kind+' · '+d.date)+'</small><h3>'+esc(d.title)+'</h3>'+(d.note?'<details><summary>Alcance</summary><p>'+esc(d.note)+'</p></details>':'')+'<button data-sales-open="'+d.id+'">Ver documento</button></div></article>').join('')+'</div>'+(!docs.length&&salesFilter23!=='Ryzen 5000'?'<p>Sin documento específico para esta selección. Elige otra familia para explorar el material disponible.</p>':'');
 $('#sales-family23').onchange=e=>{salesFilter23=e.target.value;renderSales23()};
 root.onclick=e=>{const b=e.target.closest('[data-sales-open]');if(b)openSalesDoc23(b.dataset.salesOpen)};
 renderLabs23();renderHistorical5000();
}
function openSalesDoc23(id){
 const d=salesDocs23.find(d=>d.id===id);if(!d)return;
 let viewer=$('#sales-viewer23');if(!viewer){viewer=document.createElement('dialog');viewer.id='sales-viewer23';viewer.className='sales23-viewer';document.body.append(viewer)}
 viewer.innerHTML='<div class="sales23-toolbar"><strong>'+esc(d.title)+'</strong><button id="sales-close23" aria-label="Cerrar documento">✕</button></div><div class="sales23-pages" data-original-source>'+d.pages.map((p,i)=>'<img src="'+p+'" alt="'+esc(d.title+' · Página '+(i+1)+' de '+d.pages.length)+'"/>').join('')+'</div><div class="sales23-pdf">'+link(new URL(d.pdf,'https://appduel.github.io/CPU-Duel/').href,d.pdf.endsWith('.pdf')?'Abrir PDF original':'Abrir imagen original')+'<small>Las páginas se pueden consultar sin conexión. Abrir el PDF original requiere internet.</small></div>';
 $('#sales-close23').onclick=()=>viewer.close();viewer.showModal();$('#sales-close23').focus();
}
function renderLabs23(){
 if(!activePair)return;const root=$('#amd-labs23');if(!root)return;
 const all=BENCHMARKS.filter(t=>t.manufacturerProvided&&activePair.some(id=>hasValue(t,id)));
 root.hidden=!all.length;if(!all.length)return;
 const eligible=all.filter(t=>labCategory23==='all'||t.category===labCategory23);
 if(!eligible.some(t=>t.id===labTest23))labTest23=(eligible.find(t=>activePair.every(id=>hasValue(t,id)))||eligible[0])?.id||'';
 const test=eligible.find(t=>t.id===labTest23),s=test?sourceById(test.source):null,doc=s?salesDocs23.find(d=>d.id===s.document):null;
 const difference=test&&activePair.every(id=>hasValue(test,id))?performanceDifference(test,activePair):null;
 root.innerHTML='<div class="panel-top"><h2>Pruebas publicadas por AMD</h2><span class="capsule">Datos del fabricante</span></div><p class="sales23-note">Juegos y aplicaciones · porcentajes de hasta publicados por AMD. La referencia vale 100; no son FPS ni puntajes brutos.</p><div class="sales23-filters">'+[['all','Todo'],['Gaming','Juegos'],['Productividad','Aplicaciones']].map(([v,l])=>'<button data-lab-category="'+v+'" aria-pressed="'+(labCategory23===v)+'">'+l+'</button>').join('')+'</div><label>Elige una prueba<select id="lab-test23">'+eligible.map(t=>'<option value="'+t.id+'"'+(t.id===labTest23?' selected':'')+'>'+esc(t.test.replace(' · índice relativo · fabricante','')+' · '+sourceById(t.source).publisher)+'</option>').join('')+'</select></label>'+(test?'<div class="sales23-verdict">'+(difference?(difference.tie?'Empate en esta prueba.':esc(pair()[difference.win].name)+' · +'+fmt(difference.percent)+'% más rendimiento en esta prueba.'):'Esta prueba incluye otros procesadores de referencia.')+'</div><div class="sales23-scores">'+Object.entries(test.values).map(([id,value])=>'<div class="'+brandClass(byId(id))+'"><b>'+esc(byId(id).name)+'</b><strong>'+fmt(value)+'</strong><div class="result-track"><span style="width:'+100*value/Math.max(...Object.values(test.values))+'%"></span></div><small>Índice relativo · base 100</small></div>').join('')+'</div><details><summary>Condiciones y fuente</summary><strong>'+esc(s.publisher)+'</strong><p data-original-source>'+esc(s.methodology)+'</p><p data-original-source>'+esc(test.configuration)+'</p>'+(doc?'<button id="lab-open-doc23">Ver gráfica original · página '+test.documentPage+'</button>':link(s.url,'Fuente original'))+'</details>':'<p>Sin pruebas de esta categoría para la selección.</p>');
 root.querySelectorAll('[data-lab-category]').forEach(b=>b.onclick=()=>{labCategory23=b.dataset.labCategory;labTest23='';renderLabs23()});
 const select=$('#lab-test23');if(select)select.onchange=()=>{labTest23=select.value;renderLabs23()};
 if($('#lab-open-doc23'))$('#lab-open-doc23').onclick=()=>openSalesDoc23(doc.id);
}
const duelBefore23=renderDuel;renderDuel=function(){duelBefore23();renderSales23()};
const appResultBefore23=renderAppResult;renderAppResult=function(){appResultBefore23();const test=BENCHMARKS.find(t=>t.id===selectedTest);if(test?.manufacturerProvided){const n=document.createElement('p');n.className='sales23-note';n.textContent='Datos del fabricante · índice relativo publicado; no son FPS ni puntajes brutos. Consulta las condiciones y la gráfica original.';$('#test-results').prepend(n)}};
const backBefore23=window.dueloBack;window.dueloBack=function(){const d=$('#sales-viewer23');if(d?.open){d.close();return true}return backBefore23?backBefore23():false};
// Keep manufacturer indices out of the global ranking and aggregate recommendations.
const creatorTestsBefore23=creatorTests;creatorTests=function(...args){return creatorTestsBefore23(...args).filter(t=>!t.relative)};
const rankBefore23=autoRankBank;autoRankBank=function(){const b=rankBefore23();return b?.rankingEligible===false?null:b};
if(activePair)renderSales23();

if(typeof TRANSLATIONS!=='undefined'){TRANSLATIONS.push(
 ['Cómo vender Ryzen','Como vender Ryzen','How to sell Ryzen'],
 ['Esta comparación','Esta comparação','This comparison'],['Todas las familias','Todas as famílias','All families'],
 ['Ver documento','Ver documento','View document'],['Cerrar documento','Fechar documento','Close document'],
 ['Material para','Material para','Materials for'],['7 documentos AMD · Español','7 documentos AMD · Espanhol','7 AMD documents · Spanish'],
 ['Pruebas publicadas por AMD','Testes publicados pela AMD','Tests published by AMD'],
 ['Datos del fabricante','Dados do fabricante','Manufacturer data'],['Elige una prueba','Escolha um teste','Choose a test'],
 ['Juegos y aplicaciones · porcentajes de hasta publicados por AMD. La referencia vale 100; no son FPS ni puntajes brutos.','Jogos e aplicativos · percentuais de até publicados pela AMD. A referência vale 100; não são FPS nem pontuações brutas.','Games and applications · published up-to percentages from AMD. The reference is 100; these are not FPS or raw scores.'],
 ['Índice relativo · base 100','Índice relativo · base 100','Relative index · base 100'],
 ['Condiciones y fuente','Condições e fonte','Conditions and source'],['Abrir PDF original','Abrir PDF original','Open original PDF'],
 ['Las páginas se pueden consultar sin conexión. Abrir el PDF original requiere internet.','As páginas podem ser consultadas offline. Abrir o PDF original requer internet.','Pages can be viewed offline. Opening the original PDF requires internet.'],
 ['Esta prueba incluye otros procesadores de referencia.','Este teste inclui outros processadores de referência.','This test includes other reference processors.'],
 ['Sin documento específico para esta selección. Elige otra familia para explorar el material disponible.','Sem documento específico para esta seleção. Escolha outra família para explorar os materiais disponíveis.','No specific document for this selection. Choose another family to explore available material.'],
 ['Datos del fabricante · índice relativo publicado; no son FPS ni puntajes brutos. Consulta las condiciones y la gráfica original.','Dados do fabricante · índice relativo publicado; não são FPS nem pontuações brutas. Consulte as condições e o gráfico original.','Manufacturer data · published relative index; not FPS or raw scores. Check the conditions and original chart.']
 );applyLanguage()}

function renderHistorical5000(){
 const host=$('#sales-documents23');if(!host||!historical5000)return;
 const h=historical5000, ids=activePair||[], show=salesFilter23==='all'||salesFilter23==='Ryzen 5000'||salesFilter23==='pair'&&ids.some(id=>byId(id)?.series==='Ryzen 5000');
 let panel=$('#historical5000');if(!panel){panel=document.createElement('section');panel.id='historical5000';panel.className='info-card';host.after(panel)}
 panel.hidden=!show;if(!show)return;
 const groups=h.groups.filter(g=>salesFilter23!=='pair'||ids.includes(g.cpu));const s=h.rawScores;
 panel.innerHTML='<h3>Ryzen 5000 · AMD Performance Labs (2020)</h3><p>Referencias históricas del fabricante. No se mezclan con FPS, rankings ni pruebas independientes.</p>'+groups.map(g=>'<details open><summary>'+esc(g.title)+'</summary><p>'+esc(g.notes)+'</p><div style="display:grid;gap:8px">'+g.rows.map(([test,ref,pct])=>'<div style="border-bottom:1px solid var(--line);padding:8px 0"><b>'+esc(test)+'</b><div style="color:var(--muted);font-size:13px">vs. '+esc(ref)+'</div><strong style="color:#f47742">Hasta +'+pct+'%</strong></div>').join('')+'</div></details>').join('')+'<details open><summary>'+esc(s.title)+'</summary><p>'+esc(s.notes)+'</p>'+s.scores.map(([id,v])=>'<p>'+esc(byId(id).name)+' · '+v+' puntos</p>').join('')+'<p>'+esc(s.reference.name)+' · '+s.reference.value+' puntos</p></details>'+link('https://github.com/appduel/CPU-Duel/blob/main/docs/amd-ryzen-5000-performance.md','Consultar transcripción y fuentes');
}
