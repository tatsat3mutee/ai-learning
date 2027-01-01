import html,json,re,subprocess,sys,pathlib
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter
import build as B
from plan import *
import plates
R=pathlib.Path(__file__).parent; L={t['id']:t for t in json.load(open(R/'lessons.json'))}
esc=html.escape; strip=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
where={}
for _,_,cs in PARTS:
    for c in cs:
        for i in c[4].split(): where[i]=c[0]
def title(t): 
    x=re.sub(r'^(Engine|Agent) step \d: ','Build it: ',t['title']); return re.sub(r'^(Capstone|Build it): build ','Project: build ',x)
MOD={'1':'the retrieval chapters','2':'the Agents part','3':'the Running models part','4':'the Trust part','5':'the security chapters'}
titles=sorted(((t['title'],i) for i,t in L.items() if i in where),key=lambda x:-len(x[0]))
REPL={'h-loop':'agent-loop','inf-quant':'quantization','ev-judge':'graders','ev-datasets':'error-analysis','ev-stats':'statistics'}
def fix(s,me):
    s=s.replace('(covered in Module 5, lesson 6)','(covered in the security chapters)').replace('(see Module 3, KV cache)','(see the KV cache chapter)').replace('(Module 3, parallelism lesson)','(see the scaling chapter)')
    s=re.sub(r'Module ([1-5])(?!\d)',lambda m:MOD[m[1]],s)
    keep={}
    for tt,i in titles+[(L[k]['title'],k) for k in REPL]:
        if i!=me and len(tt)>11 and tt in s and re.search(r'lessons?\b|and |Compare',s):
            k=f'\x00{len(keep)}\x00'; tgt=f'{where[i]}--{i}' if i in where else REPL[i]
            keep[k]=f'<a href="#{tgt}">{title(L[i])}</a>'; s=s.replace(tt,k)
    s=s.replace('this lesson’s exercise','the exercise below').replace('same lesson as','same point as')
    s=re.sub(r'\b(the |in your mini Cursor \()?lessons? (?=[\x00])',lambda m:(m[1] or '').replace('the ',''),s)
    s=re.sub(r'\blessons (?=\x00)','',s)
    for k,v in keep.items(): s=s.replace(k,v)
    return s
code=lambda c,cap:f'<figure class="code"><figcaption>{esc(cap)}<button class="cp" type="button">Copy</button></figcaption>{highlight(c.strip(),PythonLexer(),HtmlFormatter())}</figure>'
def exercise(e,me):
    return (f'<div class="exer"><h3>Practice: {esc(e["title"])}</h3><p>{esc(e["prompt"]).replace("`","")}</p><details><summary>Starting code</summary>{code(e["starter"],"Python")}</details>'
      f'<details><summary>Solution and output</summary>{code(e["solution"],"Python")}<figure class="out"><figcaption>Output</figcaption><pre>{esc(e["output"])}</pre></figure>'+(f'<p>{fix(esc(e["insight"]).replace("`",""),me)}</p>' if e.get('insight') else '')+'</details></div>')
def short(p):
    o=''
    for x in re.split(r'(?<=[.!?])\s+(?=[A-Z“])',p):
        if o and (len(o)>85 or len(o)+len(x)>250): break
        o=(o+' '+x).strip()
    return o
def lesson(i):
    t=L[i];f=lambda s:fix(s,i); o=[f'<h2 id="{i}">{title(t)}</h2><p class="tag">{f(t["tag"])}</p>']
    ex=sorted(t['ex'],key=lambda p:not strip(p).startswith('Example'))      # the concrete case comes first
    o+=[f'<p>{f(p)}</p>' if '<pre' not in p else f(p) for p in ex]
    def use():
      if t['use']: u=t['use'];o.append(f'<blockquote><p><b>In practice.</b> {f(u["s"])} <b>What is used:</b> {f(u["what"])} <b>Why:</b> {f(u["why"])}'+(f' <a href="{esc(u["link"][1])}" target="_blank" rel="noopener">{esc(u["link"][0])}</a>' if u.get('link') else '')+'</p></blockquote>')
    for a,b in(('fig','cap'),('fig2','cap2')):
        if t[a]: o.append(f'<figure class="fig">{t[a]}<figcaption>{f(t[b])}</figcaption></figure>')
    use()
    if t['points']: o.append('<h3>Worth remembering</h3><ul>'+''.join(f'<li>{f(p)}</li>' for p in t['points'])+'</ul>')
    if t['formulas']: o.append('<dl class="fm">'+''.join(f'<dt>{a}</dt><dd>{esc(b)}</dd>' for a,b in t['formulas'])+'</dl>')
    o+=[exercise(e,i) for e in t['exs']]
    return ''.join(o)
index=[];search=[];tot=0;ncode=0
for part,pline,cs in PARTS:
    P={'t':part,'l':pline,'c':[]};index.append(P)
    for cid,ct,line,f,ids,exonly in cs:
        ids=ids.split();recap=[];h='';prompt=''
        assert f, f'Missing chapter file for {cid}'
        base=R/'code/agent_loop' if cid=='agent-loop' else R/'code'
        h,_,toc=B.build(f,base)
        h=re.sub(r'<h2 id="([^"]+)">',r'<h2 id="s-\1">',h); 
        short_list=re.search(r'^## In short\n\n((?:- .*\n)+)',(R/f'chapters/{f}.md').read_text(),re.M)
        recap=[[None,x] for x in RECAP.get(cid) or [re.sub(r'[*`]','',x[2:]) for x in short_list[1].strip().split('\n')]]
        used=dict.fromkeys(re.findall(r'^@(?:old2?|work) (\S+)',(R/f'chapters/{f}.md').read_text(),re.M)); credit={}
        for i in used:
            for a,u in L[i]['src']: credit[u]=a
        if credit: h+='<p class="credit">Some diagrams and exercises here are adapted from AI Engineering from Scratch (MIT licence): '+', '.join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(a)}</a>' for u,a in credit.items())+'.</p>'
        if cid=='agent-loop': h='<div data-w="player"></div>'+h
        own=''.join(lesson(i) for i in ids)
        extra=''.join(exercise(e,i) for i in exonly.split() for e in L[i]['exs'])
        if extra: own+='<h2 id="more-practice">More practice</h2>'+extra
        if f and own:      # keep interview questions, exercises and files last
            k=h.find('<h2 id="s-interview-questions"'); h=h[:k]+own+h[k:]
        else: h+=own
        for i in ids:
            t=L[i];first=[short(strip(fix(p,i))) for p in t['points'][:3]]
            recap.append([i,title(t),strip(t['tag']),[x for x in first if len(x)<330],[[strip(a),b] for a,b in t['formulas'][:3]]])
        qs=[(a,fix(b,i)) for i in ids for a,b in L[i]['q']]
        if qs: h+='<h2 id="check">Check yourself</h2><p>Answer in your head first, then open.</p>'+''.join(f'<details><summary>{a}</summary><div class="ans"><p>{b}</p></div></details>' for a,b in qs)
        seen=set();ls=[]
        for i in ids:
            for k in('watch','read'):
                for x in L[i]['links'].get(k) or []:
                    if x[1] not in seen and x[1].startswith('http') and 'results?search_query' not in x[1]: seen.add(x[1]);ls.append(f'<li><a href="{esc(x[1])}" target="_blank" rel="noopener">{esc(x[0])}</a>{" (video)" if k=="watch" else ""}</li>')
            for x in L[i]['src']:
                if x[1] not in seen: seen.add(x[1]);ls.append(f'<li><a href="{esc(x[1])}" target="_blank" rel="noopener">{esc(x[0])}</a> (adapted from AI Engineering from Scratch, MIT licence)</li>')
        if ls: h+='<h2 id="deeper">Go deeper</h2><details><summary>'+str(len(ls))+' links, all optional</summary><ul>'+''.join(ls)+'</ul></details>'
        assert '\x00' not in h
        toc=[[a,strip(b)] for a,b in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>',h)]
        assert len({a for a,_ in toc})==len(toc),cid
        prose=re.sub(r'<figure class="(?:code|out)">.*?</figure>|<svg.*?</svg>|<details class="file">.*?</details>','',h,flags=re.S)
        words=len(strip(prose).split());runs=h.count('class="out"');tot+=words;ncode+=runs
        (R/f'site/ch/{cid}.html').write_text(h)
        lv,pre,obj=META[cid];P['c'].append({'id':cid,'t':ct,'l':line,'lv':lv,'pre':pre,'obj':obj,'life':LIFE[cid],'w':words,'r':runs,'full':bool(f),'s':toc,'recap':recap})
        for sid,body in re.findall(r'<h2 id="([^"]+)">(.*?)(?=<h2 id=|\Z)',prose,re.S): search.append([cid,sid,strip(body)])
VID=[]
for P in index:
    for c in P['c']:
        md=R/f"chapters/{c['id']}.md"
        for l in (re.findall(r'^- .*\(videos?\b.*$',md.read_text(),re.M) if md.exists() else []):
            m=re.match(r'- (.*?),? ?\[([^\]]+)\]\((https?://[^)]+)\).*?\(videos?[^)]*\)(?:: )?(.*)$',l)
            assert m,l
            VID.append([c['id'],m[2],m[3],m[1],re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',m[4])])
(R/'site/search.json').write_text(json.dumps(search,ensure_ascii=False))
css=(R/'site.css').read_text()
# data for the labs, and the programs people can change and run
def region(p,*need): return subprocess.run([sys.executable,'-B','-c',need[0]],cwd=R/'code',capture_output=True,text=True,check=True).stdout
(R/'site/ch/bpe.json').write_text(region('','import sys,json;sys.path.insert(0,"tokens")\nfrom formats import *\nprint(json.dumps([[a.decode("latin-1"),b.decode("latin-1")] for a,b in train(TEXT,1500)]))'))
(R/'site/ch/pages.json').write_text(region('','import sys,json;sys.path.insert(0,"retrieval")\nfrom search import *\nprint(json.dumps(dict(pages=PAGES,hints=HINTS,common=sorted(COMMON))))'))
# the tutor: five skills per chapter, each with a wrong belief to look for and what is true
TUT={};cur=None
for l in (R/'tutor/skills.txt').read_text().splitlines():
    if l.startswith('## '): cur=TUT.setdefault(l[3:].strip(),[])
    elif l and not l.startswith('#'):
        r=[x.strip() for x in l.split(' | ')]; assert len(r)==3 and all(r),l; cur.append(r)
want={c['id'] for P in index for c in P['c']}
assert set(TUT)==want and all(len(v)==5 for v in TUT.values()),('tutor/skills.txt needs five skills for each chapter',want^set(TUT),[k for k in TUT if len(TUT[k])!=5])
(R/'site/ch/tutor.json').write_text(json.dumps(TUT,ensure_ascii=False))
CAN=json.loads((R/'runnable.json').read_text()); ALSO={'grounding':['retrieval'],'quant':['transformer']}
for d in sorted({p.split('/')[0] for p in CAN}):
    fs={str(f.relative_to(R/'code')):f.read_text() for x in [d]+ALSO.get(d,[]) for f in sorted((R/'code'/x).glob('*')) if f.suffix in('.py','.json')}
    (R/f'site/ch/code-{d}.json').write_text(json.dumps({'files':fs,'np':[p for p in CAN if CAN[p]=='numpy' and p.startswith(d+'/')]},ensure_ascii=False))
js=(R/'site.js').read_text().replace('/*VIEWS*/',(R/'views.js').read_text()).replace('/*LABS*/',(R/'labs.js').read_text()).replace('/*TUTOR*/',(R/'tutor.js').read_text())
trace=subprocess.run([sys.executable,'-B','trace.py'],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
s=lambda o:json.dumps(o,ensure_ascii=False).replace('</','<\\/')
page=(R/'shell.html').read_text().replace('{{CSS}}',css).replace('{{PLATES}}',s({c[0]:plates.plate(c[0]) for p in PARTS for c in p[2]})).replace('{{INDEX}}',s({'videos':VID,'units':UNITS,'codes':CODES,'parts':index,'oldsec':{k:[v,title(L[k])] for k,v in OLDSEC.items()},'doors':[dict(zip(('id','t','l','start','route'),(d[0],d[1],d[2],d[3],d[4].split()))) for d in DOORS],'plan':[{'q':q,'t':t,'ids':ids.split(),'b':b} for q,t,ids,b in PLAN],'coming':COMING})).replace('{{TRACE}}',trace.replace('</','<\\/')).replace('{{COST}}',(R/'widgets/cost.html').read_text()).replace('{{JS}}',js)
(R/'site/index.html').write_text(page)
n=0
for P in index:
    print(P['t'])
    for c in P['c']: n+=1;print(f"  {n:>2} {c['t']:<44}{c['w']:>6} words {c['r']:>3} runs {'written' if c['full'] else 'merged'}")
print('total',tot,'words',ncode,'outputs; index',len(page),'search',(R/'site/search.json').stat().st_size)
