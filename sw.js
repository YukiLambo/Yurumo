/* Crackle Cloud offline cache: everything the game needs is cached on first visit */
const V='yurumo-v36';
const CORE=['./','./index.html','./manifest.json','./icon.png','./icon-180.png','./favicon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('message',e=>{if(e.data&&e.data.precache){caches.open(V).then(c=>Promise.all(e.data.precache.map(u=>c.match(u).then(m=>m||fetch(u).then(r=>r.ok&&c.put(u,r)).catch(()=>{})))))}});
self.addEventListener('fetch',e=>{const r=e.request;const u=new URL(r.url);if(r.method==='GET'&&((u.host==='d8j0ntlcm91z4.cloudfront.net'&&/\.(mp3|png)$/.test(u.pathname))||u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com')){e.respondWith(caches.open(V).then(c=>c.match(r.url).then(m=>m||fetch(r).then(res=>{if(res&&res.ok)c.put(r.url,res.clone());return res}))));return}if(r.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true}).then(m=>{const net=fetch(r).then(res=>{if(res&&res.ok)c.put(r,res.clone());return res}).catch(()=>m);return m||net})))});
