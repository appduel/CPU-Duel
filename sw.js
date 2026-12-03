const CACHE='cpu-duel-d22af92266a20889';
const FILES=["./", "./index.html", "./manifest.webmanifest", "./app-config.json", "assets/app-icon.svg", "assets/connectivity.css", "assets/connectivity.js", "assets/prices.css", "assets/prices.js", "assets/processors/04e5eb6f64ca114b5f.webp", "assets/processors/131fa66b739e058ede.png", "assets/processors/174c63b30f682df46a.webp", "assets/processors/2771f2f9e013cd4794.png", "assets/processors/2fdec68c5b74d7cc82.webp", "assets/processors/3540cfe1505289afdc.webp", "assets/processors/3692920efe31ed523d.webp", "assets/processors/498da5599e86d750ab.webp", "assets/processors/7ec9b6faf22228f9d9.webp", "assets/processors/8555a3cee9050919d9.webp", "assets/processors/8eda25560006e504dd.webp", "assets/processors/90f8865393e3f4d056.webp", "assets/processors/96ce91b8de6aea3f00.webp", "assets/processors/99c2dae1819ccdb823.webp", "assets/processors/a09219c43ddb84f981.webp", "assets/processors/a76e8a13d2e4c6fc5f.webp", "assets/processors/a89790fd794cf81d64.webp", "assets/processors/aa951fca574004ffce.webp", "assets/processors/b5e454a4ff073b2f4f.webp", "assets/processors/bef1a37f718ecb9272.webp", "assets/processors/c1a540130b17b88a18.webp", "assets/processors/c1a6ba7922a87015ab.webp", "assets/processors/cbaa6b212c02dc504b.webp", "assets/processors/d47eb76501804d1673.webp", "assets/processors/d667976862d27333b2.webp", "assets/processors/d70e1f1d59a27f8ec1.png", "assets/processors/db56873671909284f9.webp", "assets/processors/efaa4b66cc3b06916b.webp", "assets/processors/f89f8a3f3546388b2e.png", "data/coverage.json", "data/cpus.json", "data/price-audit.json", "data/prices.json"];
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
