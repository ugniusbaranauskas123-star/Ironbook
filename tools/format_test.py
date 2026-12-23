"""Numbers, units and dates in en, lt, de, ar, fa, hi, th: separators, percent, signs, one date rule (year only when it is another year),
right-to-left order of "3,972 / 4,550", "60×8", "+30 s", "8–10" measured on the screen, no letters as icons in the drawn numbers.
Texts that are not in lang/ yet (a branch before the texts are added) are counted as skipped.
Usage: python3 tools/format_test.py"""
import sys,os,shutil,threading,http.server,functools
from playwright.sync_api import sync_playwright
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));MARK="document.addEventListener('click',e=>{if(e.target.id==='modal')"
HOOK="window.__f={fmtD,nf,n0,n1,nt,sg,pct,setsTxt,trText,rtlNum,lsep,DTAB,DFULL,today,shopAmt,planText,setLang,textScale,trNode,rng};\n"
NB='\u00a0'
# thousands, decimals, percent, short date 23 Dec this year, shortest, list
E={'en':('4,550','128.5','25%',', '),'lt':('4 550','128,5','25 %',', '),'de':('4.550','128,5','25 %',', '),'ar':('4,550','128.5','25%','، '),'fa':('4,550','128.5','25%','، '),'hi':('4,550','128.5','25%',', '),'th':('4,550','128.5','25%',', ')}
KG={'en':'82.5 kg','lt':'82,5 kg','de':'82,5 kg','ar':'82.5 كغ','fa':'82.5 کیلو','hi':'82.5 किग्रा','th':'82.5 กก.'}
S30={'en':'+30 s','lt':'+30 s','de':'+30 s','ar':'+30 ث','fa':'+30 ث','hi':'+30 सेकंड','th':'+30 วิ'}
G={'en':'135 g','lt':'135 g','de':'135 g','ar':'135 غ','fa':'135 گ','hi':'135 ग्रा','th':'135 ก.'}
MIN={'en':'45 min','lt':'45 min','de':'45 Min.','ar':'45 د','fa':'45 دقیقه','hi':'45 मिनट','th':'45 นาที'}
DAY={'lt':('gruodžio 23 d., tr','12-23','12-23, tr'),'de':('Mi., 23. Dez.','23. Dez.','Mi., 23.12.'),'en':('Wed, Dec 23','Dec 23','Wed, 12/23')}
ok=bad=skip=0
def main():
  global ok,bad,skip
  def eq(l,what,a,b):
    global ok,bad
    c=lambda s:str(s).replace(NB,' ').replace('\u202f',' ').translate({0x200e:None,0x200f:None,0x2066:None,0x2069:None})
    if c(a)==c(b):ok+=1
    else:bad+=1;print('FAIL',l,what,repr(a),'expected',repr(b))
  d='/tmp/format_'+str(os.getpid());shutil.copytree(root,d,ignore=shutil.ignore_patterns('.git'));t=open(d+'/index.html').read();assert t.count(MARK)==1;open(d+'/index.html','w').write(t.replace(MARK,HOOK+MARK))
  class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=d));threading.Thread(target=s.serve_forever,daemon=True).start()
  try:
    with sync_playwright() as pw:
      b=pw.chromium.launch()
      for l in E:
        c=b.new_context(viewport={'width':320,'height':568},service_workers='block',locale='en-US');g=c.new_page();g.set_default_timeout(8000);errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
        g.clock.set_fixed_time('2026-12-23T12:00:00')
        for r in('**/supabase.js*','**/fonts.g*/**'):g.route(r,lambda r:r.abort())
        g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function('window.__f')
        if l!='en':g.evaluate("l=>new Promise(r=>__f.setLang(l,r))",l)
        v=lambda js:g.evaluate('()=>{const f=__f;return '+js+'}');has=lambda m:l=='en' or g.evaluate('m=>I18N_EN.includes(m)',m)
        k,dc,pc,ls=E[l]
        eq(l,'thousands',v('f.n0(4549.6)'),k);eq(l,'decimals',v('f.n1(128.46)'),dc);eq(l,'percent',v('f.pct(25)'),pc);eq(l,'list',v('f.lsep()'),ls)
        eq(l,'zero has no sign',v('f.sg(-0.04)'),'0');eq(l,'plus',v('f.sg(1.1)'),'+'+dc.replace('128','1').replace('5','1'))
        x=v('f.sg(-0.5)').translate({0x200e:None});eq(l,'minus',x[0] in '-−' and x[1:],dc.replace('128','0'))
        for q in ("''",'null',"'auto'"):eq(l,'nt '+q,v(f'f.nt({q})'),{"''":'','null':None,"'auto'":'auto'}[q])
        eq(l,'weight',v("f.setsTxt({sets:[{w:'82.5',r:''}]})"),KG[l]);eq(l,'set',v("f.setsTxt({sets:[{w:'82.5',r:'8'},{w:'',r:'12'}]})"),f"{KG[l].split(' ')[0]}×8 · 12")
        eq(l,'cardio',v("f.setsTxt({unit:'min',sets:[{w:'',r:'45'}]})"),MIN[l]);eq(l,'+30 s',v("f.trText('+30 s')"),S30[l])
        if has('{0} g'):
          eq(l,'grams',v("f.trText('135 g')"),G[l]);eq(l,'a of b',v("f.trText('204 / 198 g')"),'204 / 198 '+G[l].split(' ')[1]);eq(l,'g/kg',v("f.trText('1.5 g/kg')").split(' ')[0],'1.5')
          eq(l,'shopping',v("f.shopAmt({f:{name:'Oats'},g:1940})"),KG[l].replace('82','1').replace('5','9',1));eq(l,'shopping g',v("f.shopAmt({f:{name:'Oats'},g:133})"),G[l].replace('135','130'))
        else:skip+=5
        # dates: this year without the year, another year with it, always Latin digits and the Gregorian year
        for i,o in enumerate(('undefined',"{day:'numeric',month:'short'}",'f.DTAB')):
          y=v(f"f.fmtD('2026-12-23',{o})");z=v(f"f.fmtD('2025-03-04',{o})")
          if l in DAY:eq(l,'date '+str(i),y,DAY[l][i])
          eq(l,'no year '+y,'2026' in y,False);eq(l,'year '+z,'2025' in z,True);eq(l,'Latin digits '+y,any(ch.isdigit() and not ch.isascii() for ch in y+z),False)
        eq(l,'full date',all(q in v("f.fmtD('2026-12-23',f.DFULL)") for q in ('23','2026')),True)
        # order on the screen: the first number stands left of the second in every language (they are read as one group), the unit outside
        for txt,a,z in (('3,972 / 4,550 kcal','3','4'),('60×8','60','8'),('+30 s','+','30'),('8–10','8','10'),('-0.5 kg','-','5'),('1/22','1','22')):
          p=g.evaluate("""([txt,a,z])=>{const e=document.createElement('p');e.style.cssText='position:fixed;top:0;inset-inline:0;z-index:99';e.textContent=txt;document.body.append(e);__f.trNode(e);const n=e.firstChild,t=n.nodeValue,x=(i,k)=>{const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+k);return r.getBoundingClientRect().left},i=t.indexOf(a)<0?t.search(/[-−]/):t.indexOf(a),j=t.indexOf(z,i+a.length),o=[x(i,1),x(j,1),t];e.remove();return o}""",[txt,a,z])
          eq(l,'order '+txt+' '+p[2],p[0]<p[1],True)
        eq(l,'page errors',errs,[]);c.close()
  finally:s.shutdown();shutil.rmtree(d,ignore_errors=True)
  print(f'{ok} ok, {bad} failed, {skip} skipped (texts not in lang/ yet)');return bad>0
if __name__=='__main__':sys.exit(main())
