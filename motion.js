/* Ironbook motion layer — 10 UI animations, phone-first.
   On touch screens the mouse-based effects become tap effects; with "Reduce motion" on, nothing moves.
   1 magnetic button   2 spotlight   3 tilt card   4 scroll reveal   5 sticky header
   6 hover/press feedback   7 animated menus & sheets   8 custom cursor (mouse only)
   9 smooth scrolling   10 back-to-top button */
(function(){
  const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FINE=matchMedia('(hover:hover) and (pointer:fine)').matches;
  const scr=()=>document.getElementById('scr');
  const app=()=>document.getElementById('app');
  const curTab=()=>{const b=document.querySelector('nav button.on');return b?b.dataset.v:''};
  document.documentElement.classList.add(FINE?'mfine':'mtouch');
  if(RM)document.documentElement.classList.add('mreduce');

  /* 4 — scroll reveal: cards rise in as they enter the screen.
     A re-render on the same tab doesn't re-animate what you're already looking at. */
  let io=null,lastTab=null;
  function reveal(){
    const s=scr(),a=app();if(!s||!a||RM)return;
    const tab=curTab(),fresh=tab!==lastTab;lastTab=tab;
    if(io)io.disconnect();
    if(document.documentElement.dataset.scr)return; /* the home screen has its own entrance (index.html, homeIn) */
    io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{root:s,rootMargin:'0px 0px -6% 0px'});
    /* measure every card first, then change them: one layout calculation instead of one per card */
    const vh=s.clientHeight,C=[...a.querySelectorAll('.card')].map(el=>[el,el.getBoundingClientRect().top]);let n=0;
    if(fresh){const h=document.documentElement;h.classList.add('moving');clearTimeout(mvT);mvT=setTimeout(()=>h.classList.remove('moving'),600)}
    C.forEach(([el,top])=>{
      if(top>=vh){el.classList.add('rv');io.observe(el);return}
      if(fresh&&n<8&&el.animate)el.animate([{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:250,delay:n++*45,easing:'cubic-bezier(.22,1,.36,1)',fill:'backwards'})});
  }
  let mvT=0;
  let rq=0;const queue=()=>{cancelAnimationFrame(rq);rq=requestAnimationFrame(()=>{reveal();sticky()})};

  /* 5 — sticky header: the page title stays on top and condenses as you scroll */
  function sticky(){const s=scr();if(!s)return;document.documentElement.classList.toggle('mscrolled',s.scrollTop>12);
    /* 10 — back to top appears after scrolling down a bit */
    const b=document.getElementById('btt'),nav=document.getElementById('nav');
    /* it never covers a field or a small button: it waits until the scroll stops, then looks at what is under it */
    const on=s.scrollTop>600&&nav&&!nav.hidden;if(!b)return;clearTimeout(bT);if(!on){b.classList.remove('show');return}
    if(b.classList.contains('show')&&under(b))b.classList.remove('show');bT=setTimeout(()=>b.classList.toggle('show',!under(b)&&!document.activeElement.matches('input,select,textarea')),140)}
  let bT=0;const under=b=>{const x=b.offsetLeft+b.offsetWidth/2,y=b.offsetTop+b.offsetHeight/2,h=b.offsetWidth/2+6;
    /* the place it has when shown (not the smaller one while hidden), 6 px around it */
    const q={l:x-h,r:x+h,t:y-h,b:y+h};for(const i of document.querySelectorAll('#app input,#app select,#app textarea')){const a=i.getBoundingClientRect();if(a.width&&a.left<q.r&&q.l<a.right&&a.top<q.b&&q.t<a.bottom)return true}
    for(const [px,py] of [[x,y],[x-h,y],[x+h,y],[x,y-h],[x,y+h],[x-h,y-h],[x+h,y-h],[x-h,y+h],[x+h,y+h]])for(const e of document.elementsFromPoint(px,py)){if(e===b||b.contains(e))continue;const c=e.closest('input,select,textarea,button,a');if(c&&(c.matches('input,select,textarea')||c.getBoundingClientRect().width<innerWidth*.6))return true;break}return false};
  document.addEventListener('focusin',e=>{const b=document.getElementById('btt');if(b&&e.target.matches('input,select,textarea'))b.classList.remove('show')});
  document.addEventListener('focusout',()=>setTimeout(sticky,60))

  document.addEventListener('touchstart',()=>{},{passive:true}); /* lets iOS show :active press states */
  /* Home screen springs: stiffness and damping turned into ordinary keyframes (25 steps).
     Never use a CSS linear() curve here: iPhone (WebKit) does not run it on the graphics chip, so the sheet stutters while the page works.
     To tune the feel, change the two numbers. */
  const spring=(name,k,c,at)=>{const w=Math.sqrt(k),z=c/(2*w),d=w*Math.sqrt(1-z*z),f=t=>1-Math.exp(-z*w*t)*(Math.cos(d*t)+z*w/d*Math.sin(d*t));let T=0;
    for(let t=0;t<2;t+=.005)if(Math.abs(1-f(t))>.002)T=t+.005;const N=24;
    return [`@keyframes ${name}{`+Array.from({length:N+1},(_,i)=>`${+(i/N*100).toFixed(2)}%{${at(i===N?1:f(T*i/N))}}`).join('')+'}',`${name} ${Math.round(T*1000)}ms linear`]};
  const SH=spring('h-rise-s',350,32,v=>`transform:translateY(${((1-v)*100).toFixed(2)}%)`),PO=spring('h-pop-s',400,18,v=>`opacity:${Math.min(1,Math.max(0,v)).toFixed(3)};transform:scale(${(.6+.4*v).toFixed(4)})`),ks=document.createElement('style');
  ks.textContent=SH[0]+PO[0];document.head.appendChild(ks);document.documentElement.style.setProperty('--h-sheet',SH[1]);document.documentElement.style.setProperty('--h-pop',PO[1]);
  /* Home screen tap feedback: every button and card goes to .97 in 120 ms, then springs back; a quick tap still plays the whole press */
  let pr=null;const lift=()=>{if(!pr)return;const p=pr;pr=null;clearTimeout(p.w);if(p.t)setTimeout(()=>p.el.classList.remove('down'),Math.max(0,120-(performance.now()-p.t)))};
  const press=p=>{p.t=performance.now();p.el.classList.add('down')};
  document.addEventListener('pointerdown',e=>{lift();if(e.target.closest('input,select,textarea'))return;
    const el=e.target.closest('button,.phup,.hm .card');if(!el||el.disabled||!(document.documentElement.dataset.scr||el.closest('#modal.h')||el.closest('.gate,.wz')))return;
    const p=pr={el,t:0,w:0};if(el.matches('.card')||el.closest('#mlist'))p.w=setTimeout(()=>press(p),70);else press(p)},{passive:true});
  document.addEventListener('pointerup',()=>{if(pr&&!pr.t){clearTimeout(pr.w);press(pr)}lift()},{passive:true});
  document.addEventListener('pointercancel',()=>{if(pr&&!pr.t){clearTimeout(pr.w);pr=null}lift()},{passive:true});
  function boot(){
    const s=scr(),a=app();if(!s||!a){setTimeout(boot,50);return}
    new MutationObserver(queue).observe(a,{childList:true});
    s.addEventListener('scroll',()=>sticky(),{passive:true});
    queue();

    /* 10 — back-to-top button (smooth) */
    const b=document.createElement('button');b.id='btt';b.type='button';b.setAttribute('aria-label','Back to top');
    b.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
    b.addEventListener('click',()=>s.scrollTo({top:0,behavior:RM?'auto':'smooth'}));
    document.body.appendChild(b);

    /* 9 — smooth scrolling: tapping the tab you're already on glides back to the top, like iOS */
    document.addEventListener('click',e=>{const t=e.target.closest('nav button[data-a="tab"]');
      if(t&&t.classList.contains('on')&&s.scrollTop>0){e.stopImmediatePropagation();e.preventDefault();s.scrollTo({top:0,behavior:RM?'auto':'smooth'})}},true);

    if(RM)return;
    return; /* unslop: no magnetic buttons, spotlight, tilt or custom cursor */

    /* 1 — magnetic button: primary buttons lean toward the pointer (mouse) */
    if(FINE){
      document.addEventListener('pointermove',e=>{const btn=e.target.closest('.pri');
        document.querySelectorAll('.pri.mag').forEach(x=>{if(x!==btn){x.classList.remove('mag');x.style.transform=''}});
        if(!btn)return;const r=btn.getBoundingClientRect(),dx=e.clientX-(r.left+r.width/2),dy=e.clientY-(r.top+r.height/2);
        btn.classList.add('mag');btn.style.transform=`translate(${dx*.18}px,${dy*.3}px)`},{passive:true});
    }

    /* 2 — spotlight: a soft light follows the mouse over cards; on a phone it blooms where you tap */
    const spot=(el,x,y)=>{const r=el.getBoundingClientRect();el.style.setProperty('--mx',(x-r.left)+'px');el.style.setProperty('--my',(y-r.top)+'px')};
    if(FINE)document.addEventListener('pointermove',e=>{const c=e.target.closest('.card');if(c){spot(c,e.clientX,e.clientY);c.classList.add('lit')}
      document.querySelectorAll('.card.lit').forEach(x=>{if(x!==c)x.classList.remove('lit')})},{passive:true});
    document.addEventListener('pointerdown',e=>{
      const t=e.target.closest('button, .card');if(!t)return;
      if(!FINE){spot(t,e.clientX,e.clientY);t.classList.remove('tap');void t.offsetWidth;t.classList.add('tap');setTimeout(()=>t.classList.remove('tap'),520)}
      /* 3 — tilt card: highlighted cards tilt toward your finger while pressed */
      const c=e.target.closest('.card.glow, .card.tilt');if(c&&!e.target.closest('input,select,textarea')){
        const r=c.getBoundingClientRect(),px=(e.clientX-r.left)/r.width-.5,py=(e.clientY-r.top)/r.height-.5;
        c.style.transform=`perspective(700px) rotateX(${(-py*5).toFixed(2)}deg) rotateY(${(px*6).toFixed(2)}deg) scale(.99)`;
        const up=()=>{c.style.transform='';removeEventListener('pointerup',up);removeEventListener('pointercancel',up)};
        addEventListener('pointerup',up);addEventListener('pointercancel',up)}
    },{passive:true});
    if(FINE)document.addEventListener('pointermove',e=>{const c=e.target.closest('.card.glow, .card.tilt');
      document.querySelectorAll('.card.tilting').forEach(x=>{if(x!==c){x.classList.remove('tilting');x.style.transform=''}});
      if(!c)return;const r=c.getBoundingClientRect(),px=(e.clientX-r.left)/r.width-.5,py=(e.clientY-r.top)/r.height-.5;
      c.classList.add('tilting');c.style.transform=`perspective(900px) rotateX(${(-py*4).toFixed(2)}deg) rotateY(${(px*5).toFixed(2)}deg)`},{passive:true});

    /* 8 — custom cursor: a dot and a ring that grows over anything you can click (mouse only) */
    if(FINE){
      const dot=document.createElement('div'),ring=document.createElement('div');dot.className='cdot';ring.className='cring';
      document.body.append(dot,ring);let rx=0,ry=0,mx=0,my=0;
      addEventListener('pointermove',e=>{mx=e.clientX;my=e.clientY;dot.style.transform=`translate(${mx}px,${my}px)`;
        ring.classList.toggle('big',!!e.target.closest('button,a,input,select,label,[data-a]'))},{passive:true});
      (function loop(){rx+=(mx-rx)*.2;ry+=(my-ry)*.2;ring.style.transform=`translate(${rx}px,${ry}px)`;requestAnimationFrame(loop)})();
      document.addEventListener('mouseleave',()=>{dot.style.opacity=ring.style.opacity=0});
      document.addEventListener('mouseenter',()=>{dot.style.opacity=ring.style.opacity=''});
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
