/* The app opens from the phone's copy, with or without a connection. A new version is downloaded in the background as a whole and then takes over. */
const V='119',C='ironbook-v'+V,FN='ironbook-fonts',F=['./','./index.html','./foods.js','./planner.js','./flow.js','./lift.js','./supabase.js','./sync.js','./meals.js','./rhythm.js','./coach.js','./motion.js','./lang/master.js','./lang/rev.js','./manifest.json','./icon-192.png','./icon-512.png','./icon-180.png','./brand/ironbook-symbol.svg','./privacy.html','./terms.html','./help.html'];
const ver=u=>/\.js$/.test(u)?u+'?v='+V:u;
async function install(){
  /* languages the old copy had are needed in the new one too */
  const L=new Set();for(const k of await caches.keys())if(/^ironbook-v/.test(k))for(const r of await (await caches.open(k)).keys()){const m=new URL(r.url).pathname.match(/\/lang\/([\w-]+)\.js$/);if(m&&m[1]!=='master'&&m[1]!=='rev')L.add('./lang/'+m[1]+'.js')}
  const c=await caches.open(C);await c.addAll(F.concat([...L]).map(u=>new Request(ver(u),{cache:'reload'})));
  /* while an update is being published the page can still be the old one: then try again later, never keep a mixed copy */
  const t=await (await c.match('./index.html')).text(),t2=await (await c.match('./')).text();if(![t,t2].every(x=>x.includes('Ironbook v'+V)))throw new Error('old page')}
self.addEventListener('install',e=>{e.waitUntil(install().then(()=>self.skipWaiting(),async x=>{await caches.delete(C);throw x}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>/^ironbook-v/.test(x)&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
const keep=(n,r,x)=>{if(x&&x.ok){const y=x.clone();caches.open(n).then(c=>c.put(r,y)).catch(()=>{})}return x};
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url),root=new URL(self.registration.scope).pathname;
 if(u.hostname==='fonts.googleapis.com'||u.hostname==='fonts.gstatic.com'){e.respondWith(caches.open(FN).then(c=>c.match(r)).then(x=>x||fetch(r).then(y=>keep(FN,r,y))));return}
 if(u.origin!==location.origin||!u.pathname.startsWith(root)||u.pathname.endsWith('/sw.js'))return;
 /* the page itself, also with a sign-in answer in the address */
 const page=u.pathname===root||u.pathname===root+'index.html';
 e.respondWith(caches.open(C).then(c=>c.match(page?'./index.html':r,{ignoreSearch:!/\.js$/.test(u.pathname)})).then(x=>x||fetch(r).then(y=>keep(C,r,y))))});
