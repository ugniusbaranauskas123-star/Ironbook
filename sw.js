const C='ironbook-v56',F=['./','./index.html','./foods.js?v=56','./planner.js?v=56','./supabase.js?v=56','./motion.js?v=56','./lang/master.js?v=56','./lang/rev.js?v=56','./manifest.json','./icon-192.png','./icon-512.png','./icon-180.png','./brand/ironbook-symbol.svg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const put=(req,res)=>{if(res&&res.ok){const cl=res.clone();caches.open(C).then(c=>c.put(req,cl))}return res};
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
 if(u.hostname.includes('fonts.g')){e.respondWith(caches.match(r).then(x=>x||fetch(r).then(res=>put(r,res))));return}
 if(u.origin!==location.origin)return;
 // Newest version first; saved copy only when offline or very slow
 e.respondWith(new Promise(done=>{let ok=false;const fb=()=>caches.match(r,{ignoreSearch:true}).then(x=>x||caches.match('./index.html'));
  const t=setTimeout(()=>fb().then(x=>{if(x&&!ok){ok=true;done(x)}}),4000);
  fetch(r,{cache:'no-cache'}).then(res=>{clearTimeout(t);put(r,res);if(!ok){ok=true;done(res)}}).catch(()=>{clearTimeout(t);fb().then(x=>{if(!ok){ok=true;done(x||Response.error())}})})}))});
