// Cutroom offline cache. Bump VERSION when any file changes.
const VERSION='cutroom-v1';
const FILES=[
  './',
  'index.html',
  'manifest.webmanifest',
  'lame.min.js',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'icons/apple-touch-icon.png',
  'fonts/archivo-black-latin-400-normal.woff2',
  'fonts/bebas-neue-latin-400-normal.woff2',
  'fonts/caveat-latin-700-normal.woff2',
  'fonts/manrope-latin-400-normal.woff2',
  'fonts/manrope-latin-600-normal.woff2',
  'fonts/manrope-latin-800-normal.woff2',
  'fonts/oswald-latin-600-normal.woff2',
  'fonts/pacifico-latin-400-normal.woff2',
  'fonts/playfair-display-latin-700-italic.woff2',
  'fonts/space-mono-latin-700-normal.woff2',
];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const timeout=(p,ms)=>Promise.race([p,new Promise((_,rej)=>setTimeout(()=>rej(new Error('timeout')),ms))]);
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin)return;
  if(r.mode==='navigate'||u.pathname.endsWith('/index.html')){
    // page: newest when online, cached copy when offline
    e.respondWith(timeout(fetch(r),4000).then(res=>{if(res.ok){const c=res.clone();caches.open(VERSION).then(x=>x.put('index.html',c))}return res})
      .catch(()=>caches.match('index.html').then(m=>m||caches.match('./'))));
    return;
  }
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r).then(res=>{if(res.ok){const c=res.clone();caches.open(VERSION).then(x=>x.put(r,c))}return res})));
});
