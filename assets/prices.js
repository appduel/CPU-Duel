let pricing20=JSON.parse(document.getElementById('cpu-prices').textContent);
const market20={PE:['Perú','PEN','es-PE','🇵🇪'],MX:['México','MXN','es-MX','🇲🇽'],AR:['Argentina','ARS','es-AR','🇦🇷'],BR:['Brasil','BRL','pt-BR','🇧🇷'],CL:['Chile','CLP','es-CL','🇨🇱']};
const storeCountry20={"impacto.com.pe":'PE',"memorykings.pe":'PE',"cyccomputer.pe":'PE',"compuvisionperu.pe":'PE',"infotec.com.pe":'PE',"computershopperu.com":'PE',"mipclista.com.pe":'PE',"mesajil.com":'PE',"loginstore.com":'PE',"cybercatsac.com":'PE',"ventyweb.com":'PE',"rayotec.pe":'PE',"store.teslards.pe":'PE','cyberpuerta.mx':'MX','venex.com.ar':'AR','compragamer.com':'AR','epictechperu.com':'PE','sercoplus.com':'PE','kabum.com.br':'BR','terabyteshop.com.br':'BR','spdigital.cl':'CL','pcfactory.cl':'CL','winpy.cl':'CL'};
function validPriceFeed20(feed){
 if(!feed||feed.schemaVersion!==1||!Array.isArray(feed.offers)||feed.offers.length>5000||!feed.fx||feed.fx.base!=='USD')return false;
 return feed.offers.every(o=>{let url;try{url=new URL(o.url)}catch{return false}return byId(o.cpu)&&market20[o.country]&&o.currency===market20[o.country][1]&&Number.isFinite(o.amount)&&o.amount>0&&url.protocol==='https:'&&storeCountry20[url.hostname.replace(/^www\./,'')]===o.country&&/^\d{4}-\d{2}-\d{2}$/.test(o.checkedAt)&&['in_stock','listed','out_of_stock'].includes(o.status)});
}
function localPrice20(amount,country){const m=market20[country];return new Intl.NumberFormat(m[2],{style:'currency',currency:m[1],maximumFractionDigits:country==='CL'||country==='AR'?0:2}).format(amount)}
function dollarPrice20(o){const rate=pricing20.fx.rates?.[o.currency];return Number.isFinite(rate)&&rate>0?o.amount/rate:null}
function dollarText20(o){const amount=dollarPrice20(o);return amount===null?'US$ sin conversión disponible':'≈ US$ '+new Intl.NumberFormat('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}).format(amount)}
function offersForCpu20(id,country){return pricing20.offers.filter(o=>o.cpu===id&&o.country===country&&o.currency===market20[country][1]&&o.status!=='out_of_stock'&&Number.isFinite(o.amount)&&o.amount>0).sort((a,b)=>a.amount-b.amount||a.store.localeCompare(b.store))}
function compactOffer20(o,primary=false){return '<div class="price20-offer '+(primary?'price20-primary':'')+'"><div><b>'+esc(o.store)+'</b><strong>'+esc(localPrice20(o.amount,o.country))+'</strong><span class="price20-usd">'+esc(dollarText20(o))+'</span><small>'+esc(o.payment)+'</small>'+(o.condition!=='Producto individual'?'<small>'+esc(o.condition)+'</small>':'')+'<small>Consulta: '+esc(o.checkedAt)+'</small></div>'+link(o.url,'Ver oferta')+'</div>'}
function renderCpuPrices22(){
 if(!activePair)return;
 const country=$('#app-country').value,m=market20[country];
 document.querySelectorAll('#cpu-cards > .card').forEach((card,i)=>{
  const c=pair()[i];if(!c)return;
  let box=card.querySelector('.cpu-price22');
  if(!box){box=document.createElement('div');box.className='cpu-price22';(card.querySelector('.art-caption')||card.querySelector('.cpu-art')).after(box)}
  const offers=offersForCpu20(c.id,country),offer=offers[0],high=offers[offers.length-1];
  box.innerHTML='<small>'+esc(m[3]+' '+m[0])+'</small>'+(offer?'<strong>'+esc(localPrice20(offer.amount,country))+'</strong><span>'+esc(dollarText20(offer))+'</span>'+link(offer.url,offer.store)+'<small>Consulta: '+esc(offer.checkedAt)+'</small>'+(high!==offer?'<small>Precio máximo: '+esc(localPrice20(high.amount,country))+'</small>':''):'<b>Sin oferta verificada en este país</b>');
 });
}
function ensurePricePlacement20(){
 const prices=$('#prices'),technology=$('#technology');if(!prices||!technology)return;const parent=prices.parentElement;if(parent?.tagName==='DETAILS')parent.hidden=true;if(technology.nextElementSibling!==prices)technology.after(prices);prices.hidden=false;const nav=$('.quick-links');if(nav&&!nav.querySelector('[data-section="prices"]')){const button=document.createElement('button');button.dataset.section='prices';button.setAttribute('aria-pressed','false');button.textContent='Precios';const before=nav.querySelector('[data-section="videos"]');if(before)before.before(button);else nav.append(button)}
}
const peruReferenceStores20=[["Importaciones Impacto","11c83553_b"],["SercoPlus","11gyxf5ksv"],["Memory Kings","11h9rxnbfy"],["C&C Computer","11b86vrh6q"],["Compu & Vision","11b5ywp3g7"],["Infotec","11b5ysch94"],["Grupo Computer Shop","11x0qbxln2"],["Mi PC Lista","11x60v5x88"],["Mesajil Hermanos","11fjvzs83k"],["Loginstore","1ptyggbqz"],["Cybercat S.A.C","11pq0vhbz2"],["Venty","11bbwp44gc"],["Rayotec","11y2cxk05k"],["Teslards","11ll7hc1tr"]];
function renderPeruReferences20(country){
 const cards=$('#price-cards');if(!cards)return;
 let panel=$('#peru-reference-stores20');
 if(!panel){panel=document.createElement('details');panel.id='peru-reference-stores20';panel.className='info-card price20-more';cards.after(panel);}
 panel.hidden=country!=='PE';
 if(country!=='PE')return;
 const available=new Set(pricing20.offers.filter(o=>o.country==='PE'&&o.status!=='out_of_stock').map(o=>o.store.toLowerCase()));
 panel.innerHTML='<summary><b>🇵🇪 Tiendas de referencia – Perú ('+peruReferenceStores20.length+')</b></summary><p>Referencias comerciales para cotizar procesadores. La inclusión no implica stock, precio verificado ni afiliación.</p><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:8px">'+peruReferenceStores20.map(([name,id])=>'<div style="border:1px solid var(--line);border-radius:9px;padding:10px;min-width:0">'+link('https://www.google.com/search?kgmid=%2Fg%2F'+id,name)+(available.has(name.toLowerCase())?'<small style="display:block;color:var(--muted)">Con ofertas registradas</small>':'')+'</div>').join('')+'</div>';
}
function renderPriceOffers20(){
 if(!activePair)return;const country=$('#app-country').value,m=market20[country],all=pricing20.offers.filter(o=>o.country===country&&o.status!=='out_of_stock'),count=new Set(all.map(o=>o.cpu)).size;
 renderCpuPrices22();
 $('#prices-title').textContent='Precios en '+m[0];const badge=$('#prices .panel-top .capsule');if(badge)badge.textContent=count+' CPU con precio · '+m[1];
 let strip=$('#price-country-strip');if(!strip){strip=document.createElement('div');strip.id='price-country-strip';strip.className='price20-countries';$('#prices-title').closest('.panel-top').after(strip)}
 strip.innerHTML=Object.entries(market20).map(([id,v])=>'<button data-price-country="'+id+'" aria-pressed="'+(id===country)+'">'+v[3]+' '+esc(v[0])+'</button>').join('');strip.onclick=e=>{const b=e.target.closest('[data-price-country]');if(b){$('#app-country').value=b.dataset.priceCountry;$('#app-country').dispatchEvent(new Event('change'))}};
 $('#price-note').innerHTML='Precios consultados por modelo exacto. No incluyen envío. El equivalente en US$ es aproximado; la tienda o tu banco pueden usar otro tipo de cambio. '+link('https://www.exchangerate-api.com','Fuente del cambio')+' · '+esc(pricing20.fx.asOf)+'.';
 $('#price-cards').innerHTML=pair().map(c=>{const offers=offersForCpu20(c.id,country),first=offers[0],search='https://www.google.com/search?q='+encodeURIComponent(c.name+' precio '+m[0]);return '<article class="info-card price20-card '+brandClass(c)+'"><h3>'+esc(c.name)+'</h3>'+(first?'<div class="price20-extremes"><div><div class="price20-label">Precio más bajo</div>'+compactOffer20(first,true)+'</div>'+(offers.length>1?'<div><div class="price20-label">Precio más alto</div>'+compactOffer20(offers[offers.length-1],true)+'</div>':'<div class="price20-label">Única oferta registrada</div>')+'</div>'+(offers.length>2?'<details class="price20-more"><summary>Ver otras ofertas ('+(offers.length-2)+')</summary>'+offers.slice(1,-1).map(o=>compactOffer20(o)).join('')+'</details>':''):'<div class="price20-missing"><b>Sin oferta verificada en este país</b><p>Conservamos el modelo y sus pruebas. No usamos el precio de otra variante.</p>'+link(search,'Buscar precio')+'</div>')+'</article>'}).join('');
}
const renderPricesBefore20=renderPrices;
renderPrices=function(){renderPricesBefore20();ensurePricePlacement20();renderPriceOffers20();renderPeruReferences20($('#app-country').value)};
const chipsetBefore20=chipsetAdvice;
chipsetAdvice=function(c){
 const base=chipsetBefore20(c);if(c.brand!=='AMD')return base;
 const use=$('#chipset-use')?.value||'balanced';let options;
 if(c.socket==='AM4')options=c.watts<=65&&use==='budget'?[['A520','Para gastar menos'],['B550','Más opciones de expansión']]:[['B550','Opción equilibrada'],['X570','Más conexiones y expansión']];
 else if(c.socket==='AM5')options=use==='expansion'?[['X870','USB4 y conectividad'],['X870E','Más expansión para SSD y tarjetas']]:use==='budget'&&c.watts<=65?[['A620','Para gastar menos, sin OC de CPU'],['B850','Más opciones para ampliar el equipo']]:c.cores>=12&&c.watts>=120?[['B850','Equilibrio con un VRM adecuado'],['X870E','Más conectividad y expansión']]:[['B650','Buena compra para juegos y trabajo'],['B850','Plataforma con opciones más recientes']];
 else return base;
 return {...base,options:options.map(([chipset,reason])=>({chipset,reason})),main:options.map(o=>o[0]).join(' / '),extra:options.map(o=>o[0]).join(' / '),why:'Dos opciones según presupuesto y conexiones. Revisa soporte del procesador, BIOS y VRM del modelo de placa. Un chipset más caro no garantiza más FPS. '+(c.socket==='AM5'&&c.series.includes('8000')?'Las conexiones disponibles también dependen de esta APU.':'')};
};
const buildAdviceBefore20=renderBuildAdvice;
renderBuildAdvice=function(){buildAdviceBefore20();if(!activePair)return;document.querySelectorAll('#build-advice .simple-build').forEach((card,i)=>{const c=pair()[i],advice=chipsetAdvice(c);if(c.brand!=='AMD'||!advice.options)return;const target=card.querySelector('.simple-build-item > div');if(target)target.innerHTML='<small>Dos opciones de placa</small><div class="chipsets20">'+advice.options.map(o=>'<div><strong>'+esc(o.chipset)+'</strong><span>'+esc(o.reason)+'</span></div>').join('')+'</div><p>Confirma compatibilidad y BIOS de la placa.</p>'})};
const renderDuelBefore20=renderDuel;
renderDuel=function(){renderDuelBefore20();ensurePricePlacement20();renderCpuPrices22()};
function setupPrices20(){
 ensurePricePlacement20();
 try{const saved=localStorage.getItem('cpu-duel-country');if(market20[saved])$('#app-country').value=saved}catch{}
 $('#app-country').onchange=()=>{try{localStorage.setItem('cpu-duel-country',$('#app-country').value)}catch{}renderPrices()};
 // Static hosting reads a new committed feed; standalone HTML keeps its embedded snapshot.
 // Connectivity module owns cache validation, refresh and reconnection.
}
setupPrices20();
