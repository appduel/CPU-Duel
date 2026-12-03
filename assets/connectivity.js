/* Connectivity and cached market data. Catalogue and all images are bundled. */
const PRICE_CACHE_KEY='cpu-duel-prices-v1';
let priceConnection21='snapshot';
function newerFeed21(candidate,current){
 if(!validPriceFeed20(candidate)||typeof candidate.updated!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(candidate.updated))return false;
 if(candidate.updated>new Date().toISOString().slice(0,10))return false;
 return candidate.updated>=current.updated;
}
function loadCachedPrices21(){
 try{const saved=JSON.parse(localStorage.getItem(PRICE_CACHE_KEY));if(newerFeed21(saved,pricing20)){pricing20=saved;priceConnection21='saved'}}catch{}
}
async function syncPrices21(){
 if(!['https:','http:'].includes(location.protocol)||location.hostname==='appassets.androidplatform.net')return;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),10000);
 try{
  const response=await fetch('./data/prices.json',{cache:'no-store',signal:controller.signal});
  if(!response.ok)throw new Error('HTTP');const feed=await response.json();
  if(!newerFeed21(feed,pricing20))throw new Error('Invalid feed');
  pricing20=feed;priceConnection21='online';try{localStorage.setItem(PRICE_CACHE_KEY,JSON.stringify(feed))}catch{}
 }catch{priceConnection21='saved'}finally{clearTimeout(timer);renderPriceOffers20();renderConnection21()}
}
function renderConnection21(){
 const root=document.getElementById('connection-status21');if(!root)return;
 const local=location.hostname==='appassets.androidplatform.net'||location.protocol==='file:';
 root.textContent=local?'Copia interna · datos '+DATABASE.updated:!navigator.onLine?'Sin conexión · datos guardados':'CPU Duel v1.0 · datos '+DATABASE.updated;
 root.dataset.offline=String(local||!navigator.onLine);
}
const compactOfferBefore21=compactOffer20;
compactOffer20=function(o,primary=false){
 const age=Math.max(0,Math.floor((Date.now()-Date.parse(o.checkedAt+'T00:00:00Z'))/86400000));
 return compactOfferBefore21(o,primary)+(age>7?'<p class="price-stale21">Precio anterior: confirma el importe y stock en la tienda.</p>':'');
};
const priceOffersBefore21=renderPriceOffers20;
renderPriceOffers20=function(){
 priceOffersBefore21();const note=$('#price-note');if(note&&activePair){
  const marker=document.createElement('small');marker.className='price-sync21';
  marker.textContent=priceConnection21==='online'?'Catálogo consultado en línea. Cada oferta conserva su fecha de verificación.':'Usando una copia guardada. Los precios pueden haber cambiado.';note.append(marker);
 }
};
window.dueloBack=function(){
 const modal=document.querySelector('dialog[open]');if(modal){modal.close();return true}
 if(!document.querySelector('#ranking').hidden){$('#compare-tab').click();return true}
 if(activePair){$('#reset-duel').click();return true}return false;
};
const footerSources=document.querySelector('#bottom-sources > summary');if(footerSources)footerSources.textContent='Fuentes y metodología · '+SOURCES.length+' referencias';
// Keep the ranking readable: one familiar app or game, no per-resolution menu.
const rankSelect21=$('#rank-metric'),rankNames21=new Set(['PassMark CPU Mark','Cinebench 2024','Cinebench R23','Cinebench 2026','Geekbench 6','Blender 4.5','7-Zip','Índice de aplicaciones','F1 25','Cyberpunk 2077','Promedio publicado','PassMark Gaming Score','AviUtl']);
if(rankSelect21){for(const option of [...rankSelect21.options])if(!rankNames21.has(option.value))option.remove();if(!rankSelect21.value)rankSelect21.value='PassMark CPU Mark';renderRank()}
loadCachedPrices21();renderPriceOffers20();renderConnection21();syncPrices21();
window.addEventListener('online',()=>{renderConnection21();syncPrices21()});
window.addEventListener('offline',renderConnection21);
if('serviceWorker' in navigator&&location.protocol==='https:'&&location.hostname!=='appassets.androidplatform.net')navigator.serviceWorker.register('./sw.js').catch(()=>{});
