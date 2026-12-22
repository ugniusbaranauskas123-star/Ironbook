"""Checks before a release that need no browser. Run it on the release branch, after the version was raised.
Usage: python3 tools/release_check.py <new version number> [--local]     (--local: without asking GitHub)"""
import sys,os,re,json,glob,subprocess
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));v=int(sys.argv[1]);bad=[];n=0
def T(name,x,info=''):
  global n;n+=1
  if not x:bad.append(f'{name}: {str(info)[:300]}')
rd=lambda f:open(os.path.join(root,f),encoding='utf-8').read()
sh=lambda *c:subprocess.run(c,cwd=root,capture_output=True,text=True).stdout
if '--local' not in sys.argv:
  R={l.split('\t')[1][11:]:l.split('\t')[0] for l in sh('git','ls-remote','--heads','origin').splitlines()};m=R.get('main')
  T('GitHub answers',bool(m));T(f'backup-v{v-1} is the live version',m and R.get(f'backup-v{v-1}')==m,(R.get(f'backup-v{v-1}'),m))
  live=re.search(r"V='(\d+)'",sh('git','show',f'{m}:sw.js') if m else '');T('live version is the one before',live and int(live[1])==v-1,live and live[1])
  T('branch stands on the live version',m and sh('git','merge-base','HEAD',m).strip()==m)
t=rd('index.html');sw=rd('sw.js');T('sw.js version',re.findall(r"V='(\d+)'",sw)==[str(v)],re.findall(r"V='(\d+)'",sw));T('version text once',re.findall(r'Ironbook v(\d+)',t)==[str(v)],re.findall(r'Ironbook v(\d+)',t));T('?v= everywhere the same',set(re.findall(r'\?v=(\d+)',t))=={str(v)},set(re.findall(r'\?v=(\d+)',t)))
rows=re.findall(r'^\| v(\d+) \|.*',rd('CHANGELOG.md'),re.M);line=re.search(r'^\| v\d+ \|.*',rd('CHANGELOG.md'),re.M)
T('CHANGELOG: this version first, once',rows[:1]==[str(v)] and rows.count(str(v))==1,rows[:3]);T('CHANGELOG: phone ⏳',line and line[0].rstrip().endswith('| ⏳ |'));T('CHANGELOG: names the backup branch',line and f'backup-v{v-1}' in line[0])
# languages
dec=json.JSONDecoder()
def parts(f):
  x=rd(f);a=x.index('=[')+1;L,k=dec.raw_decode(x[a:]);b=x.index('=[',a+k)+1;return L,dec.raw_decode(x[b:])[0]
M,G=parts('lang/master.js');marks=lambda s:sorted(re.findall(r'\{\w+\}',s));L=[f for f in sorted(glob.glob(root+'/lang/*.js')) if not f.endswith(('master.js','rev.js'))]
T('29 languages beside English',len(L)==29,len(L));T('no English text twice',len(set(M))==len(M),[k for k in set(M) if M.count(k)>1][:5]);T('LEGAL_T en: 36 pieces',len(G)==36,len(G))
for f in L:
  l=os.path.basename(f)[:-3];x,g=parts('lang/'+l+'.js');T(l+': as many texts as English',len(x)==len(M),(len(x),len(M)));T(l+': no empty text',all(isinstance(s,str) and s.strip() for s in x+g))
  d=[M[i] for i in range(min(len(x),len(M))) if marks(x[i])!=marks(M[i])];T(l+': the same {0} marks',not d,d[:3]);T(l+': 36 legal pieces with the same marks',len(g)==36 and all(marks(p)==marks(q) for p,q in zip(g,G)),len(g))
# files the app opens without internet
F=re.findall(r"'(\./[^']*)'",sw[sw.index('F=['):sw.index('];',sw.index('F=['))+1]);T('sw.js: every file exists',all(x=='./' or os.path.exists(os.path.join(root,x)) for x in F),[x for x in F if x!='./' and not os.path.exists(os.path.join(root,x))])
S=re.findall(r'<script src="([^"?]+)',t);T('scripts of the page are in sw.js F',all('./'+s in F for s in S),[s for s in S if './'+s not in F]);J=[os.path.basename(f) for f in glob.glob(root+'/*.js') if not f.endswith('sw.js')];T('every js file is used by the page',all(j in S for j in J),[j for j in J if j not in S])
for f in sh('git','ls-files').splitlines():
  if f.endswith(('.html','.js','.md','.py','.json')):
    x=rd(f);T(f+': no conflict marks',not re.search(r'^(<{7} |={7}$|>{7} )',x,re.M))
for f in J+['sw.js']+['lang/'+os.path.basename(x) for x in glob.glob(root+'/lang/*.js')]:r=subprocess.run(['node','--check',os.path.join(root,f)],capture_output=True,text=True);T(f+': readable by the browser',r.returncode==0,r.stderr)
for i,s in enumerate(re.findall(r'<script>(.*?)</script>',t,re.S)):r=subprocess.run(['node','--check','-'],input=s,capture_output=True,text=True);T(f'index.html script {i+1}: readable',r.returncode==0,r.stderr)
T('index.html: health is stripped from uploads','noHealth(body)' in t);T('nothing left uncommitted','--local' in sys.argv or not sh('git','status','--porcelain').strip(),sh('git','status','--porcelain'))
for x in bad:print('FAIL',x)
print(f'passed {n-len(bad)}, failed {len(bad)}');sys.exit(bool(bad))
