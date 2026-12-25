/* Ironbook: barbell, plates and warm-up sets (v113), the same movement on other equipment (v117). Numbers only: no screen, no storage; the same file runs in the browser and in node (tools/plates_test.js). */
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
/* ---------- equipment busy (v117): the same movement on something else ----------
   group: [joints it loads, "exercise:station[:other joints][:kind a person may not want, as in BG_META]"]. Same station = the same thing is busy.
   Stations: d dumbbells, w body only (needs nothing), the rest are gym things. Best match first in every group. No honest match (leg extension: only a sissy squat, hard on the knees) = not here. Joints: k knee, b lower back, s shoulder, w wrist, e elbow, h hip, n neck */
const MOVE=[
['swe','Bench press:bench|Dumbbell bench press:d|Machine chest press:mcp|Smith machine bench press:smith|Decline bench press:bench|Decline dumbbell press:d|Decline machine press:mdp|Weighted dips:dips|Dips:dips|Floor press:d|Push-up:w::pu|Deficit push-up:w::pu'],
['swe','Incline bench press:bench|Incline dumbbell press:d|Incline machine press:mip|Incline Smith machine press:smith|Landmine press:land|Deficit push-up:w::pu'],
['s','Cable fly:cable|Pec deck:pec|Machine fly:pec|Dumbbell fly:d|Cable crossover:cable|Seated cable fly:cable|High-to-low cable fly:cable'],
['s','Low-to-high cable fly:cable|Incline cable fly:cable|Incline dumbbell fly:d|Pec deck:pec'],
['eb','Barbell row:bar|Seated cable row:crow|Machine row:mrow:e|Chest-supported row:d:e|T-bar row:tbar|Dumbbell row:d|Chest-supported T-bar row:tbar:e|Smith machine row:smith|Pendlay row:bar|Underhand barbell row:bar|Yates row:bar|Seal row:bar:e|Single-arm cable row:cable:e|Single-arm machine row:mrow:e|Wide-grip seated cable row:crow|Close-grip seated cable row:crow|Meadows row:land|Kroc row:d|Helms row:d|Kneeling single-arm cable row:cable:e|High-to-low cable row:cable:e|Inverted row:w:se'],
['se','Lat pulldown:lat|Assisted pull-up:apu:sew|Pull-up:pub:sew|Single-arm lat pulldown:cable|Neutral-grip lat pulldown:lat|Wide-grip lat pulldown:lat|Close-grip lat pulldown:lat|Reverse-grip lat pulldown:lat|Chin-up:pub:sew|Neutral-grip pull-up:pub:sew|Wide-grip pull-up:pub:sew|Weighted pull-up:pub:sew'],
['s','Straight-arm pulldown:cable|Rope straight-arm pulldown:cable|Cable pullover:cable|Machine pullover:mpo|Dumbbell pullover:d'],
['se','Overhead press:bar:seb|Dumbbell shoulder press:d:sen|Machine shoulder press:msp|Smith machine shoulder press:smith|Seated dumbbell press:d:sen|Landmine shoulder press:land|Standing dumbbell press:d:senb|Arnold press:d:sen|Push press:bar:sebk|Z press:bar:seb|Pike push-up:w:swen:pu'],
['s','Lateral raise:d|Cable lateral raise:cable|Machine lateral raise:mlr|Seated lateral raise:d|Lean-away lateral raise:d|Cable Y-raise:cable'],
['s','Front raise:d|Cable front raise:cable|Plate front raise:plate'],
['s','Rear delt fly:d:sb|Reverse pec deck:pec|Rear delt cable fly:cable|Machine rear delt fly:pec|Face pull:cable|Bent-over rear delt raise:d:sb|Rear delt row:d:sb|Band pull-apart:band'],
['sw','Upright row:bar|Cable upright row:cable'],
['n','Shrugs:bar|Barbell shrug:bar|Dumbbell shrug:d|Smith machine shrug:smith|Cable shrug:cable|Trap bar shrug:trap'],
['ew','Barbell curl:bar|EZ-bar curl:ez|Dumbbell curl:d|Cable curl:cable|Machine curl:mcu|Incline dumbbell curl:d|Drag curl:bar|Bayesian cable curl:cable|Single-arm cable curl:cable|High cable curl:cable|Zottman curl:d|Waiter curl:d|21s:ez'],
['ew','Preacher curl:ez|EZ-bar preacher curl:ez|Machine preacher curl:mpc|Dumbbell preacher curl:d|Concentration curl:d|Spider curl:ez|Cable curl:cable'],
['ew','Hammer curl:d|Rope hammer curl:cable|Cross-body hammer curl:d'],
['e','Triceps pushdown:cable|Rope pushdown:cable|Straight-bar pushdown:cable|V-bar pushdown:cable|Single-arm pushdown:cable|Reverse-grip pushdown:cable:ew|Machine triceps extension:mtr|Triceps kickback:d|Cable triceps kickback:cable|Triceps dips:dips:swe|Bench dips:w:swe|Diamond push-up:w:swe:pu'],
['es','Overhead triceps extension:cable|Cable overhead triceps extension:cable|Rope overhead extension:cable|Overhead dumbbell extension:d|Skull crusher:ez|EZ-bar skull crusher:ez|Dumbbell skull crusher:d|Machine triceps extension:mtr:e'],
['swe','Close-grip bench press:bench|JM press:bench|Triceps dips:dips|Machine triceps extension:mtr:e|Close-grip push-up:w::pu|Diamond push-up:w::pu'],
['kbh','Back squat:rack::sq|Smith machine squat:smith::sq|Hack squat:hack:kh:sq|Leg press:legp:kh|Goblet squat:d::sq|Pendulum squat:pend:kh:sq|V-squat:vsq:kh:sq|Belt squat:belt:kh:sq|Front squat:rack::sq|Pause squat:rack::sq|Safety bar squat:rack::sq|Box squat:rack:kh:sq|Zercher squat:rack::sq|Heel-elevated goblet squat:d::sq'],
['kh','Bulgarian split squat:d::lu|Dumbbell lunge:d::lu|Walking lunge:d::lu|Reverse lunge:d::lu|Split squat:w::lu|Smith machine lunge:smith::lu|Single-leg leg press:legp|Step-up:box:k|Lateral lunge:d::lu|Curtsy lunge:d::lu'],
['bh','Romanian deadlift:bar|Dumbbell Romanian deadlift:d|Stiff-leg deadlift:bar|Single-leg Romanian deadlift:d|Good morning:rack|Cable pull-through:cable|Hamstring back extension:hyp:b|Back extension:hyp:b|Hyperextension:hyp:b|Kettlebell swing:kb'],
['kbh','Deadlift:bar|Trap bar deadlift:trap|Sumo deadlift:bar|Rack pull:rack:bh|Deficit deadlift:bar|Snatch-grip deadlift:bar|Dumbbell Romanian deadlift:d:bh'],
['k','Leg curl:lcu|Lying leg curl:lcu|Seated leg curl:slc|Standing leg curl:stc|Single-leg leg curl:lcu|Stability ball leg curl:ball|Nordic curl:w|Glute-ham raise:ghr'],
['h','Hip thrust:bench|Machine hip thrust:mht|Smith machine hip thrust:smith|Dumbbell hip thrust:d|Barbell glute bridge:bar|B-stance hip thrust:bench|Single-leg hip thrust:w|Glute bridge:w'],
['h','Glute kickback machine:mgk|Cable kickback:cable|Donkey kick:w'],
['h','Hip abduction machine:mab|Cable hip abduction:cable|Banded side walk:band|Fire hydrant:w'],
['','Standing calf raise:mca|Leg press calf raise:legp|Smith machine calf raise:smith|Dumbbell calf raise:d|Donkey calf raise:mdc|Single-leg calf raise:w|Seated calf raise:msc'],
['bn','Cable crunch:cable|Machine crunch:mcr|Decline sit-up:sit|Crunch:w:n|Reverse crunch:w:b'],
['b',"Hanging leg raise:pub|Captain's chair knee raise:capt|Hanging knee raise:pub|Lying leg raise:w|Reverse crunch:w"],
['k','Stationary bike:bike|Elliptical:ell|Incline treadmill walk:tm|Rowing machine:rowm:b|Stair climber:stair|Treadmill run:tm|Assault bike:abike|Ski erg:ski:sb']];
const G=MOVE.map(([j,L])=>L.split('|').map(x=>{const [n,st,jj,k]=x.split(':');return {n,st,j:jj||j,k:k||''}})),NEED={gym:()=>true,db:s=>s==='d'||s==='w',home:s=>s==='w'};
/* what can be done instead of exercise n. o: {place gym|db|home, pain [joints], no [names or kinds not wanted], has [names already in the workout]}. At most 6, one or two from each station */
function busy(n,o={}){const out=[],seen={},lc=x=>String(x).toLowerCase(),no=(o.no||[]).map(lc),has=(o.has||[]).map(lc),ok=NEED[o.place]||NEED.gym,own=new Set(G.flat().filter(x=>x.n===n).map(x=>x.st));
  for(const g of G){if(!g.some(x=>x.n===n))continue;for(const x of g)if(x.n!==n&&!own.has(x.st)&&ok(x.st)&&!out.includes(x.n)&&(!o.only||o.only(x.n))&&!has.includes(lc(x.n))&&!no.includes(lc(x.n))&&!(x.k&&no.includes(x.k))&&!(o.pain||[]).some(p=>x.j.includes(p))&&(seen[x.st]=(seen[x.st]||0)+1)<3)out.push(x.n)}
  return out.slice(0,6)}
return {P,BAR,DEF,MAXN,KIND,kind,gear,sides,load,warm,group,MOVE:G,busy}})();
