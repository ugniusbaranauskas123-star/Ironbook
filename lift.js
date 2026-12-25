/* Ironbook: barbell, plates and warm-up sets (v113). Numbers only: no screen, no storage; the same file runs in the browser and in node (tools/plates_test.js). */
window.IB_LIFT=(()=>{
/* which bar an exercise needs: s straight, z EZ, t trap. Only exercises where the typed weight is a loaded bar. Smith and other machines, landmine, dumbbells = not here */
const KIND={};
[['s',['Bench press','Incline bench press','Decline bench press','Close-grip bench press','JM press','Deadlift','Rack pull','Deficit deadlift','Snatch-grip deadlift','Power clean','Barbell row','Pendlay row','Underhand barbell row','Yates row',
  'Overhead press','Push press','Z press','Barbell shrug','Barbell curl','Drag curl','Back squat','Front squat','Pause squat','Zercher squat','Thruster','Romanian deadlift','Stiff-leg deadlift','Good morning','Sumo deadlift','Hip thrust','Barbell glute bridge']],
 ['z',['EZ-bar curl','EZ-bar preacher curl','EZ-bar skull crusher','Skull crusher']],['t',['Trap bar deadlift','Trap bar shrug']]].forEach(([k,L])=>L.forEach(n=>KIND[n]=k));
/* no warm-up line: the typed weight is only added to the body, or the exercise is held for time */
const BODY=/push-up|pull-up|chin-up|\bdips?\b|plank|\bhang\b|hold$|sit-up|crunch$|raise$|carry$|rollout|muscle-up|lunge|nordic|burpee|jump|bug$|V-up|climber|glute-ham|back extension|hyperextension|pinch|trainer|roller|wall|kickback|band|inverted|pistol|toes-to|dragon|twist|donkey kick|hydrant|frog|step-|sissy|stability/i,
  LEVER=/lateral raise|front raise|calf raise|cable crunch|machine crunch|rear delt/i;
const P=[25,20,15,10,5,2.5,1.25,1,.5],BAR={s:20,z:10,t:25},DEF={bars:BAR,pl:{25:4,20:4,15:2,10:2,5:2,2.5:2,1.25:2,1:0,.5:0}},MAXN=12;
const kind=n=>KIND[n]||'';
/* the person's own set; anything missing or impossible = the usual one */
const gear=g=>{const b={},p={};for(const k in BAR){const v=+((g||{}).bars||{})[k];b[k]=v>=1&&v<=60?v:BAR[k]}for(const x of P){const v=((g||{}).pl||{})[x];p[x]=Number.isInteger(+v)&&v!=null&&v!==''&&+v>=0?Math.min(MAXN,+v):DEF.pl[x]}return {bars:b,pl:p}};
const r2=x=>Math.round(x*100)/100,memo=new Map();
/* every weight of one side that can be put together, with the fewest plates for it (then the fewest sizes). Units of 0.25 kg */
function sides(pl){const key=P.map(x=>pl[x]||0).join();if(memo.has(key))return memo.get(key);let M=new Map([[0,[]]]);
  for(const x of P){const n=pl[x]||0;if(!n)continue;const u=Math.round(x*4),N=new Map(M);for(const [s,L] of M)for(let i=1;i<=n;i++){const t=s+u*i,o=N.get(t);const L2=L.concat(Array(i).fill(x));if(!o||o.length>L2.length||o.length===L2.length&&new Set(o).size>new Set(L2).size)N.set(t,L2)}M=N}
  const R=[...M.entries()].sort((a,b)=>a[0]-b[0]).map(([s,L])=>[s/4,L]);if(memo.size>20)memo.clear();memo.set(key,R);return R}
/* plates of one side for a total weight w: the closest that can be built; equally close = the lighter one. {w, side, exact} */
function load(w,k,g){const G=gear(g),bar=G.bars[k];if(!bar||!(w>=0))return null;const R=sides(G.pl),t=(w-bar)/2;let lo=0,hi=R.length-1;while(lo<hi){const m=lo+hi+1>>1;if(R[m][0]<=t+1e-9)lo=m;else hi=m-1}
  let b=R[lo];const n=R[lo+1];if(n&&n[0]-t<t-b[0]-1e-9)b=n;const T=r2(bar+2*b[0]);return {w:T,bar,side:b[1],exact:Math.abs(T-w)<.005}}
const step=(w,db)=>db?(w<10?1:2):w>=30?2.5:w>=10?2:1;
/* warm-up before the first working set: [{w, r}], lightest first, always lighter than the working weight and clearly apart.
   n exercise, w working weight, few = a beginner: two steps at most */
function warm(n,w,g,few){w=+w;if(!(w>0))return [];const k=kind(n),L=[],gap=Math.max(k?5:1,w*.08),add=(x,r)=>{const p=L[L.length-1];if(x>0&&w-x>=gap-1e-9&&(!p||x-p.w>=gap-1e-9))L.push({w:x,r})};
  if(k){const G=gear(g),bar=G.bars[k],/* closest to the share, but never much heavier than meant when plates are few */at=p=>{const c=load(w*p,k,G).w,top=w*(p+.08);if(c<=top)return c;const R=sides(G.pl).filter(s=>bar+2*s[0]<=top);return R.length?r2(bar+2*R[R.length-1][0]):0};if(w<bar+5)return [];
    add(bar,10);if(few){add(at(.7),3);return L.slice(0,2)}add(at(.5),5);add(at(.7),3);if(w>=80)add(at(.85),w>=140?1:2);return L}
  if(BODY.test(n)&&!LEVER.test(n))return [];const db=/dumbbell|goblet|hammer|arnold|kettlebell|concentration|curl$/i.test(n)&&!/cable|machine|leg curl/i.test(n);if(w<(db?8:15))return [];
  const rd=x=>{const s=step(x,db);return r2(Math.round(x/s)*s)};add(rd(w*.5),8);add(rd(w*.75),4);return L}
/* [25,25,5] -> [[2,25],[1,5]] */
const group=L=>L.reduce((a,x)=>{const p=a[a.length-1];p&&p[1]===x?p[0]++:a.push([1,x]);return a},[]);
return {P,BAR,DEF,MAXN,KIND,kind,gear,sides,load,warm,group}})();
