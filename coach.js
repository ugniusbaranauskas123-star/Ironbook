/* Ironbook: plans a coach sends to a client. No screen, no storage, no network: only how the rows of the server table "coach_plans" get into the client's own data.
   row  = {id, coach_id, client_id, kind:'workout'|'meal', data, off, updated_at (written by the server)}
   data = workout {n, name, ex:[{name,sets,reps,ss}]} · meal {n, name, type, meals:[{name,items:[{food,g}]}], foods:[own foods used in it]};  n = place in the order
   In S: a normal workout day / meal plan with id 'co_<row id>' and co = {c: coach, n, h: fingerprint as it was sent, off:1 after leaving the coach}.
   S.profile['co:<row id>'] = the version (updated_at) that was taken over. A version is taken once: what the client deletes stays deleted until the coach sends a newer one.
   The client's own days and plans are never touched. A coach's plan the client has changed is kept as the client's own copy when a newer version comes or the coach takes it back. */
window.COACH=(()=>{
const str=(v,m)=>String(v==null?'':v).trim().slice(0,m),num=(v,a,b)=>{v=+v;return isFinite(v)?Math.min(b,Math.max(a,v)):a},arr=v=>Array.isArray(v)?v:[],ID=/^[\w.:-]{1,80}$/;
/* only what is known and in sensible limits gets in; null = nothing usable */
function clean(kind,d){if(!d||typeof d!=='object')return null;const o={n:num(d.n,0,1e15),name:str(d.name,80)};
  if(kind==='workout'){o.ex=arr(d.ex).slice(0,40).map((e,i)=>{const x={name:str(e&&e.name,120),sets:num(e&&e.sets,1,20),reps:str(e&&e.reps,20)};if(i&&e.ss===true)x.ss=true;return x}).filter(e=>e.name);if(o.ex[0])delete o.ex[0].ss;o.name=o.name||'Workout';return o.ex.length?o:null}
  if(kind!=='meal')return null;
  o.name=o.name||'My plan';o.type=d.type==='train'?'train':'rest';
  o.meals=arr(d.meals).slice(0,12).map(m=>({name:str(m&&m.name,60)||'Meal',items:arr(m&&m.items).slice(0,40).filter(x=>x&&ID.test(x.food)&&+x.g>0).map(x=>({food:x.food,g:num(x.g,0,5000)}))}));
  const used=new Set(o.meals.flatMap(m=>m.items.map(x=>x.food)));
  o.foods=arr(d.foods).slice(0,200).filter(f=>f&&used.has(f.id)&&ID.test(f.id)&&str(f.name,120)).map(f=>({id:f.id,name:str(f.name,120),kcal:num(f.kcal,0,1000),p:num(f.p,0,100),c:num(f.c,0,100),f:num(f.f,0,100)}));
  return used.size?o:null}
/* what counts as "changed by the client" */
const core=(kind,x)=>kind==='workout'?[x.name,x.ex.map(e=>[e.name,+e.sets,String(e.reps),!!e.ss])]:[x.name,x.type,x.meals.map(m=>[m.name,m.items.map(i=>[i.food,+i.g])])];
const on=x=>!!(x&&x.co&&!x.co.off),K=id=>'co:'+id;
/* env = {hash, toEn}. Changes S; returns how many plans came (add) and were taken back (gone); any = S was changed */
function apply(S,rows,coach,env){const P=S.profile,r={add:0,gone:0,any:false},hit=()=>{r.any=true};
  arr(rows).filter(x=>x&&x.coach_id===coach&&ID.test(x.id)&&x.updated_at).sort((a,b)=>((a.data||{}).n||0)-((b.data||{}).n||0)).forEach(w=>{
    const kind=w.kind,L=kind==='workout'?S.templates=S.templates||[]:kind==='meal'?S.plans=S.plans||[]:null;if(!L)return;
    const id='co_'+w.id,i=L.findIndex(x=>x.id===id),cur=L[i];
    if(String(P[K(w.id)]||'')>=w.updated_at){if(cur&&cur.co&&cur.co.off&&!w.off){delete cur.co.off;hit()}return}
    const own=cur&&(!cur.co||env.hash(core(kind,cur))!==cur.co.h);
    if(w.off){if(cur){if(own)delete cur.co;else L.splice(i,1);r.gone++}P[K(w.id)]=w.updated_at;hit();return}
    const d=clean(kind,w.data);if(!d)return;
    d.name=env.toEn(d.name);if(d.meals)d.meals.forEach(m=>m.name=env.toEn(m.name));
    const x=kind==='workout'?{id,name:d.name,ex:d.ex}:{id,name:d.name,type:d.type,meals:d.meals};x.co={c:coach,n:d.n,h:env.hash(core(kind,x)),d:w.updated_at.slice(0,10)};
    if(own){const y=JSON.parse(JSON.stringify(cur));y.id='x'+env.hash([id,P[K(w.id)]||'']);y.name+=' (copy)';delete y.co;if(!L.some(z=>z.id===y.id))L.push(y)}
    if(cur)L[i]=x;else if(kind==='meal')L.unshift(x);else L.push(x);
    if(d.foods){S.custom=S.custom||[];d.foods.forEach(f=>{if(!S.custom.some(c=>c.id===f.id))S.custom.push(f)})}
    P[K(w.id)]=w.updated_at;r.add++;hit()});
  return r}
/* no longer with this coach: the plans stay and become the client's own */
function leave(S,coach){let any=false;[S.templates,S.plans].forEach(L=>arr(L).forEach(x=>{if(on(x)&&x.co.c!==coach){x.co.off=1;any=true}}));return any}
const days=S=>arr(S.templates).filter(on).sort((a,b)=>a.co.n-b.co.n);
return {clean,apply,leave,on,days,core,key:K}})();
