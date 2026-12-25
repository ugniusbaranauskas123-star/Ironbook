/* Equipment busy: the map of movements.   Usage: node tools/busy_test.js [--list] */
global.window=global;require('../lift.js');const G=IB_LIFT,fs=require('fs'),src=fs.readFileSync(__dirname+'/../index.html','utf8'),cut=(a,z)=>{const i=src.indexOf(a);return eval('('+src.slice(i+a.length-1,src.indexOf(z,i)+1)+')')};
let ok=0,bad=0;const T=(n,x,i)=>{if(x)ok++;else if(++bad<25)console.log('FAIL',n,JSON.stringify(i||'').slice(0,300))};
const EX=cut('const EXLIB={','};'),META=cut('const BG_META={',"};"),POOL=cut('const BG_POOL={',"};"),all=Object.values(EX).flat(),in1=n=>G.MOVE.filter(g=>g.some(x=>x.n===n)),J='kbswehn';
G.MOVE.forEach((g,i)=>{g.forEach(x=>{T('in the exercise list: '+x.n,all.includes(x.n));T('joints '+x.n,[...x.j].every(j=>J.includes(j)));T('kind '+x.n,['','sq','lu','pu','pl','ju'].includes(x.k),x);
  /* the same joints and kinds as the beginner plan knows (at least those) */const m=(META[x.n]||'').split('|');if(META[x.n]){T('as careful as the beginner plan: '+x.n,[...m[1]].every(j=>x.j.includes(j)),[x.j,m[1]]);T('same kind: '+x.n,!m[2]||m[2]===x.k,[x.k,m[2]])}
  });T('group '+i+': once each',new Set(g.map(x=>x.n)).size===g.length);T('group '+i+': two stations or more',new Set(g.map(x=>x.st)).size>1,g.map(x=>x.n))});
const cardio=EX.Cardio;let none=[];
for(const n of all){const L=G.busy(n);if(in1(n).length)T('gym: something for '+n,L.length>0,L);else none.push(n);T('never itself, never twice, six at most',!L.includes(n)&&new Set(L).size===L.length&&L.length<=6,L);T('cardio stays cardio',L.every(x=>cardio.includes(x)===cardio.includes(n)),[n,L]);
  for(const place of ['gym','db','home'])for(const p of J){const st=x=>in1(x).flat().filter(y=>y.n===x),Q=G.busy(n,{place,pain:[p]});T('painful place respected',Q.every(x=>st(x).some(y=>!y.j.includes(p))),[n,p,Q]);T('place respected',Q.every(x=>place==='gym'||st(x).every(y=>y.st==='w'||place==='db'&&y.st==='d')),[n,place,Q])}
  T('not wanted, already there',!G.busy(n,{no:['sq','lu','pu',(L[0]||'').toUpperCase()],has:[L[1]||'-']}).some(x=>x===L[0]||x===L[1]||/push-up|goblet|lunge/i.test(x)),[n,G.busy(n,{no:['sq','lu','pu']})])}
/* exercises of the ready-made programs must have an answer in a gym */
const prog=[...new Set([...src.slice(src.indexOf('const PROGS='),src.indexOf('const EXLIB={')).matchAll(/X\('([^']+)'/g)].map(m=>m[1]))];prog.forEach(n=>T('ready-made program: '+n,G.busy(n).length>0||/plank|^leg extension$/i.test(n),G.busy(n)));T('programs found',prog.length>25,prog.length);
T('bench',G.busy('Bench press').slice(0,3).join()==='Dumbbell bench press,Machine chest press,Smith machine bench press',G.busy('Bench press'));T('lat pulldown is not offered another lat pulldown',!G.busy('Lat pulldown').some(x=>/lat pulldown/i.test(x)&&x!=='Single-arm lat pulldown'));T('unknown: nothing',!G.busy('My own exercise').length);
if(process.argv.includes('--list')){all.forEach(n=>console.log(n,'->',G.busy(n).join(', ')))}else console.log('without an answer:',none.join(', '));
console.log(`passed ${ok}, failed ${bad}`);process.exit(bad?1:0);
