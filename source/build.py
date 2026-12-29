import html, json, pathlib, re, subprocess, sys
import markdown
from pygments import highlight
from pygments.lexers import PythonLexer, TextLexer, get_lexer_for_filename
from pygments.formatters import HtmlFormatter
B=pathlib.Path(__file__).parent
def snippet(ref, code):
    f,_,r=ref.partition('#'); text=(code/f).read_text()
    if r.startswith('lines:'):
        a,b=map(int,r[6:].split('-')); return '\n'.join(text.splitlines()[a-1:b]).rstrip()
    if r:
        m=re.search(rf'[ \t]*# region {r}\n(.*?)\n[ \t]*# endregion',text,re.S); assert m,ref; import textwrap; return textwrap.dedent(m[1]).rstrip()
    return text.rstrip()
def lexer(f): return PythonLexer() if f.endswith('.py') else get_lexer_for_filename(f)
cache={}
def run(cmd, code):
    if cmd not in cache:
        p=subprocess.run([sys.executable,'-B',*cmd.split()],cwd=code,capture_output=True,text=True,timeout=120)
        cache[cmd]=(p.stdout+p.stderr).rstrip(); assert 'Traceback' not in cache[cmd],cache[cmd]
    return cache[cmd]
def old(i):
    if not OLD: OLD.update({t['id']:t for t in json.loads((B/'lessons.json').read_text())})
    return OLD[i]
OLD={}
def RUN(p):
    f=B/'runnable.json'; return f' data-run="{html.escape(p)}"' if f.exists() and p in json.loads(f.read_text()) else ''
def build(name, code):
    src=re.sub(r'^@include (\S+)$',lambda m:(B/f'chapters/{m[1]}.md').read_text().strip(),(B/f'chapters/{name}.md').read_text(),flags=re.M); plain=[]; blocks=[]; out=[]; det=False
    def stash(h): blocks.append(h); return f'\n\n<div data-b="{len(blocks)-1}"></div>\n\n'
    md=lambda t: markdown.markdown(t,extensions=['tables','toc','fenced_code'])
    def flush(buf): return md('\n'.join(buf))
    parts=[]; buf=[]; detbuf=None; title=''
    def emit(line):
        (detbuf if detbuf is not None else buf).append(line)
    def close():
        nonlocal detbuf
        if detbuf is not None:
            h=stash(f'<details><summary>{re.sub(r"`([^`]+)`",r"<code>\1</code>",html.escape(title))}</summary><div class="ans">{md(chr(10).join(detbuf))}</div></details>'); detbuf=None; buf.append(h)
    for line in src.splitlines():
        if line.startswith('??? '):
            close(); title=line[4:]; detbuf=[]; plain.append('**'+title+'**\n'); continue
        if detbuf is not None and (line.startswith('#') or line.startswith('@run') or line.startswith('@files')): close()
        if line.startswith('@files '): buf.append('\n\n## All the code\n\n')
        if line.startswith('@code '):
            _,ref,*cap=line.split(' ',2); c=snippet(ref,code)
            emit(stash(f'<figure class="code"><figcaption>{html.escape(cap[0] if cap else ref.split('#')[0])}<button class="cp" type="button">Copy</button></figcaption>{highlight(c,lexer(ref.split("#")[0]),HtmlFormatter(nowrap=False))}</figure>'))
            plain.append(f'```python\n# {cap[0] if cap else ref}\n{c}\n```')
        elif line.startswith('@run '):
            o=run(line[5:],code); emit(stash(f'<figure class="out"{RUN(line[5:])}><figcaption>$ python {html.escape(line[5:])}</figcaption><pre>{html.escape(o)}</pre></figure>'))
            plain.append(f'```\n$ python {line[5:]}\n{o}\n```')
        elif line.startswith('@files'):
            for f in line.split()[1:] or ('types_.py','scripted.py','demo_repo.py','show.py','loop_v1.py','break_v1.py','tools.py','loop.py','run_good.py','break_v2.py','cost.py','chat_api.py','use_real_model.py','exercises.py'):
                c=re.sub(r'^# (end)?region.*\n?','',(code/f).read_text(),flags=re.M).strip()
                (emit if detbuf is not None and False else buf.append)(stash(f'<details class="file"><summary><code>{f}</code></summary><figure class="code"><figcaption>{f}<button class="cp" type="button">Copy</button></figcaption>{highlight(c,lexer(f),HtmlFormatter())}</figure></details>'))
        elif line.startswith('@include '): raise AssertionError('includes are expanded first')
        elif line.startswith('@old'):
            t=old(line.split()[1]); two=line.startswith('@old2 '); cp=line.split(' ',2)[2:]
            emit(stash(f'<figure class="fig">{t["fig2" if two else "fig"]}<figcaption>{html.escape(cp[0]) if cp else t["cap2" if two else "cap"]}</figcaption></figure>'))
        elif line.startswith('@work '):
            _,i,cap=line.split(' ',2); e=old(i)['exs'][0]
            emit(stash(f'<figure class="code"><figcaption>{html.escape(cap)}<button class="cp" type="button">Copy</button></figcaption>{highlight(e["solution"].strip(),PythonLexer(),HtmlFormatter())}</figure>'))
            emit(stash(f'<figure class="out"><figcaption>Output</figcaption><pre>{html.escape(e["output"])}</pre></figure>'))
        elif line.startswith('@fig '):
            import figures; _,nm,*cp=line.split(' ',2)
            emit(stash(f'<figure class="fig">{figures.F[nm]}<figcaption>{html.escape(cp[0]) if cp else ""}</figcaption></figure>'))
        elif line.startswith('@widget '): emit(stash(f'<div data-w="{line[8:]}"></div>'))
        else: emit(line); plain.append(line)
    close(); body=flush(buf)
    while 'data-b="' in body: body=re.sub(r'<div data-b="(\d+)"></div>',lambda m:blocks[int(m[1])],body)
    body=re.sub(r'<table>.*?</table>',lambda m:'<div class="scroll">'+m[0]+'</div>',body,flags=re.S)
    toc=re.findall(r'<h2 id="([^"]+)">(.*?)</h2>',body)
    return body,'\n'.join(plain),toc
if __name__=='__main__':
    code=B/'code/agent_loop'; body,plain,toc=build('agent-loop',code)
    trace=subprocess.run([sys.executable,'-B','trace.py'],cwd=B,capture_output=True,text=True,check=True).stdout.strip()
    t=(B/'template.html').read_text()
    words=len(re.sub(r'```.*?```','',plain,flags=re.S).split())
    safe=lambda s:s.replace('</','<\\/')
    prompt=("I'm studying this chapter. Act as my tutor: answer from the chapter first, say when you go beyond it, "
            "and quiz me when I ask.\n\n# The agent loop\n\n"+plain)
    t=t.replace('{{BODY}}',body).replace('{{TOC}}',''.join(f'<a href="#{i}">{x}</a>' for i,x in toc)).replace('{{TRACE}}',safe(trace)).replace('{{PLAIN}}',safe(json.dumps(prompt))).replace('{{MIN}}',str(round(words/220)))
    (B/'book.html').write_text(t); print('words',words,'bytes',len(t),'sections',len(toc))
