"""Ironbook translation check.
Runs the app in English and in each language, opens every screen and sheet,
and lists every text that is still shown in English.
Usage:  python3 tools/i18n_check.py            (all languages)
        python3 tools/i18n_check.py lt de      (only some)
Needs:  pip install playwright && python3 -m playwright install chromium
Exit code 1 when something is untranslated (brand names, units and food/sport
words that are the same in that language are ignored)."""
import json,re,subprocess,sys,os,glob
# a language file also holds the terms and privacy after the first list: read only the first one
first=lambda t:json.JSONDecoder().raw_decode(t.lstrip())[0]
here=os.path.dirname(os.path.abspath(__file__));root=os.path.dirname(here)
langs=sys.argv[1:] or sorted(re.search(r"\['([^']+)'\]",open(f).read()).group(1) for f in glob.glob(root+'/lang/*.js') if not f.endswith(('master.js','rev.js')))
# four browsers at once, each with its own port and result file
P=[];every=['en']+[l for l in langs if l!='en']
for k in range(4):
  if every[k::4]:o=f'/tmp/ironbook_i18n_seen_{k}.json';P.append((o,subprocess.Popen([sys.executable,here+'/i18n_detect.py']+every[k::4],env={**os.environ,'I18N_PORT':str(8780+k),'I18N_OUT':o})))
r={}
for o,x in P:
  if x.wait():sys.exit('i18n_detect failed')
  r.update(json.load(open(o)))
en=r['en']['seen']
src=open(root+'/index.html').read();a=src.index('const EXLIB={');b=src.index('};',a)
ex=set(x or y for x,y in re.findall(r"'([^']+)'|\"([^\"]+)\"",src[a:b]))
M=first((lambda t:t[t.index('['):t.rindex(']')+1])(open(root+'/lang/master.js').read()))
skip={'a@b.lt','Ironbook','iPhone:','Android:','auto'}
PAT=[re.escape(m).replace(re.escape('{0}'),'.+?').replace(re.escape('{1}'),'.+?').replace(re.escape('{2}'),'.+?') for m in M if '{' in m]
bad=0
# texts no code uses any more: their place in lang/ stays (positions never move), but they must not come back
UNUSED=['⚡ {0}','Synced ✓','✓ Done','‹ Back','‹ List','‹ All clients','Step by step ›','✓ Liked','✓ done today','saved ✓','Account created ✓','List copied ✓','Meal swapped ✓','Using your real maintenance ✓','−15s']
allsrc=src+''.join(open(root+'/'+f).read() for f in ('planner.js','flow.js','meals.js','motion.js'))
for u in UNUSED:
  if u not in M:bad=1;print('POSITION LOST:',u)
  if (u[0] if u[0]=='⚡' else u) in allsrc:bad=1;print('USED AGAIN:',u)
for l in langs:
  T=first((lambda t:t[t.index('=[')+1:])(open(root+f'/lang/{l}.js').read()))
  L=[t for t in r[l]['seen'] if t in en and not t.startswith('TOAST:') and t not in skip and not re.fullmatch(r"[-+·\s\d.,:/×≈%]*(kcal|kg|g|min|s)?[\s\d.,%]*",t)]
  def known(t):
    if t in M: return True
    m=re.fullmatch(r'(Protein|Carbs|Fat) [\d.,]+ g',t)       # a name with its amount: fine when this language really uses the same word
    if m and T[M.index(m[1])]==m[1]: return True
    if any(re.fullmatch(rx,t) for rx in PAT): return True
    parts=[x.strip(' …') for x in re.split(r' · |, | \+ ',t)]
    return len(parts)>1 and all(known(x) or re.fullmatch(r"[-+·\s\d.,:/×≈%✓]*(kcal|kg|g|min|s)?[\s\d.,%✓]*",x) for x in parts)
  missing=[t for t in L if not known(t)]        # text that is not in lang/master.js at all -> must be added
  same=[t for t in L if t in M]                 # in master, but this language keeps the English word
  if missing or r[l]['errs']: bad=1
  print(f"{l}: {len(missing)} missing from master.js, {len(same)} same as English, {len(r[l]['errs'])} errors")
  for t in missing: print('   MISSING:',t)
sys.exit(bad)
