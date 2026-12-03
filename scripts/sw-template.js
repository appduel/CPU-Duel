const CACHE='cpu-duel-__REVISION__';
const FILES=__FILES__;
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(FILES))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('cpu-duel-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 const request=event.request,url=new URL(request.url);
 if(request.method!=='GET'||url.origin!==self.location.origin||url.pathname.endsWith('.apk'))return;
 const base=new URL('./',self.location.href).pathname;if(!url.pathname.startsWith(base))return;
 if(request.mode==='navigate'||url.pathname.endsWith('/data/prices.json')){
  event.respondWith((async()=>{
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),5000);
   try{const response=await fetch(request,{signal:controller.signal});if(!response.ok)throw new Error('HTTP');const cache=await caches.open(CACHE);await cache.put(request,response.clone());return response}
   catch{const cached=await caches.match(request,{ignoreSearch:true})||(request.mode==='navigate'?await caches.match(new URL('./index.html',self.location.href)):null);return cached||Response.error()}
   finally{clearTimeout(timer)}
  })());return;
 }
 event.respondWith(caches.match(request).then(cached=>cached||fetch(request)));
});
