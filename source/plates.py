"""One drawing per chapter, 320 x 200. Classes: l line, d dashed, k ink fill, w paper fill, h highlight, s soft fill, t/tb text."""
import math,random
R=lambda x,y,w,h,c='w',r=0:f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" class="{c}"'+(f' rx="{r}"' if r else '')+'/>'
C=lambda x,y,r,c='k':f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" class="{c}"/>'
P=lambda d,c='l':f'<path d="{d}" class="{c}"/>'
T=lambda x,y,s,c='t',a='middle':f'<text x="{x:g}" y="{y:g}" class="{c}" text-anchor="{a}">{s}</text>'
pl=lambda pts:'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
def tick(x,y,s=7,c='l'): return P(f'M{x-s} {y} L{x-s*.25:g} {y+s*.7:g} L{x+s} {y-s*.8:g}',c)
def cross(x,y,s=6,c='l'): return P(f'M{x-s} {y-s} L{x+s} {y+s} M{x+s} {y-s} L{x-s} {y+s}',c)
def arrow(x1,y1,x2,y2,c='l'):
    a=math.atan2(y2-y1,x2-x1);q=lambda b:f'{x2-9*math.cos(a+b):.1f} {y2-9*math.sin(a+b):.1f}'
    return P(f'M{x1} {y1} L{x2} {y2} M{q(.5)} L{x2} {y2} L{q(-.5)}',c)
def learning():
    r=random.Random(4);pts=[(40+i*17,155-i*6.6+r.uniform(-24,24)) for i in range(15)]
    n=len(pts);mx=sum(p[0] for p in pts)/n;my=sum(p[1] for p in pts)/n
    m=sum((x-mx)*(y-my) for x,y in pts)/sum((x-mx)**2 for x,_ in pts);f=lambda x:my+m*(x-mx)
    return ''.join(P(f'M{x:g} {y:.1f} V{f(x):.1f}','d') for x,y in pts)+P(f'M20 {f(20):.1f} L300 {f(300):.1f}','l b')+''.join(C(x,y,6.5,'h o') for x,y in pts)
def networks():
    L=[(50,[60,100,140]),(125,[35,78,122,165]),(200,[35,78,122,165]),(275,[78,122])];hot={(0,1),(1,0),(2,2),(3,0)};o=''
    for a in range(3):
        for i,y in enumerate(L[a][1]):
            for j,z in enumerate(L[a+1][1]):
                if not((a,i) in hot and (a+1,j) in hot): o+=P(f'M{L[a][0]} {y} L{L[a+1][0]} {z}','thin')
    o+=P('M50 100 L125 35 L200 122 L275 78','l b')
    return o+''.join(C(x,y,14,'h o' if (a,i) in hot else 'w o') for a,(x,ys) in enumerate(L) for i,y in enumerate(ys))
def measuring():
    f=lambda k:[(60+200*t/40,170-140*(1-(1-t/40)**k)) for t in range(41)]
    return P(pl(f(4.2))+' L260 170 L60 170 Z','s')+P('M60 25 V170 H265')+P('M60 170 L260 30','d')+P(pl(f(4.2)),'l b')+C(*f(4.2)[9],9,'h o')
def tokens():
    o='';x=24;W=[('un',44,'h'),('believ',84,'w'),('able',62,'h'),('!',28,'w')]
    for t,w,c in W: o+=R(x,38,w,46,c+' o')+T(x+w/2,69,t,'tb th' if c=='h' else 'tb');o+=P(f'M{x+w/2} 84 V118','d')+T(x+w/2,140,{'un':'403','believ':'61298','able':'481','!':'0'}[t]);x+=w+18
    r=random.Random(2);x=24
    for t,w,c in W:
        for i in range(int(w//9)): h=r.uniform(4,24);o+=R(x+i*9+2,178-h,6,h,'k')
        x+=w+18
    return o
def transformer():
    xs=[34,76,118,160,202,244,286];o=''
    for i,w in ((0,1.2),(1,5.5),(2,1.8),(4,3),(6,1.2)):
        a,b=xs[i],xs[5];h=abs(b-a);y=138-h*.62;o+=f'<path d="M{a} 138 C{a} {y:g} {b} {y:g} {b} 138" class="l" style="stroke-width:{w}"/>'
    return o+''.join(R(x-16,140,32,32,('h o' if i==5 else 'w o')) for i,x in enumerate(xs))
def api():
    return R(18,56,92,88,'w o')+R(210,56,92,88,'h o')+''.join(R(30,72+i*18,w,6,'kn') for i,w in enumerate((60,44,54)))+T(256,112,'{ }','tx th')+arrow(118,82,202,82,'l b')+arrow(202,118,118,118,'l b')
def loop():
    n=[(160,38,'h'),(248,100,'w'),(160,162,'w'),(72,100,'w')]
    return P('M160 38 C215 38 248 60 248 100 C248 140 215 162 160 162 C105 162 72 140 72 100 C72 60 105 38 160 38','l b')+''.join(f'<path d="M-8 -8 L9 0 L-8 8 Z" class="k" transform="translate({x} {y}) rotate({a})"/>' for x,y,a in ((225,59,42),(225,141,138),(95,141,222),(95,59,-42)))+''.join(R(x-34,y-17,68,34,c+' o') for x,y,c in n)+''.join(T(x,y+5,t,'tb') for (x,y,_),t in zip(n,('model','tools','results','check')))
def tools():
    o=R(20,28,96,144,'h o')+T(68,106,'agent','tb th')
    for i,t in enumerate(('read','edit','test','shell')):
        y=46+i*36;o+=P(f'M116 {y} H{176}','l b')+C(124,y,5,'k')+R(176,y-13,12,26,'k')+R(188,y-15,106,30,'w o')+T(241,y+5,t,'tb')
    return o+P('M150 141 v26','l b')
def context():
    o=R(96,16,128,168,'o n');y=16
    for h,c,t in ((26,'k',''),(20,'s o',''),(54,'w o',''),(38,'h o','')): o+=R(96,y,128,h,c);y+=h
    return o+P('M240 16 h14 V154 h-14')+P('M96 154 H224','l b')+T(160,176,'room to answer','tf')+''.join(P(f'M108 {74+i*10} H{200-i*14}','thin') for i in range(4))+''.join(R(20,40+i*24,52,14,'s') +P(f'M20 {47+i*24} H72','d') for i in range(5))
def retrieval():
    r=random.Random(7);o='';hit={(1,3),(3,1),(4,5)}
    for c in range(6):
        for q in range(7):
            x=22+c*47;y=18+q*24;h=(c,q) in hit;o+=R(x,y,38,16,'h o' if h else 'w');o+='' if h else R(x+5,y+6,r.randint(12,26),4,'s')
    return o+f'<circle cx="235" cy="142" r="32" class="l b n"/>'+P('M258 165 L284 190','l bb')
def grounding():
    o=R(20,30,150,140,'w o');n={1:1,3:2,5:3}
    for i,w in enumerate((118,96,122,84,110,70)): o+=R(34,48+i*19,w,6,'kn')
    for i,y in ((0,48),(2,98),(4,148)):
        ly=48+i*19+3;x=34+(118,96,122,84,110,70)[i]+4;o+=P(f'M{x} {ly} C205 {ly} 195 {y} 226 {y}')+C(x+2,ly,4.5,'h o')+R(226,y-17,72,34,'h o')+R(236,y-7,46,4,'kn')+R(236,y+3,30,4,'kn')
    return o
def memory():
    o=P('M20 118 H300','l b')
    for i in range(6): x=36+i*49;o+=R(x-11,107,22,22,'h o' if i<4 else 'w o')
    o+=P('M196 60 l-12 24 h14 l-12 26','l bb')+P('M210 96 C226 60 250 60 268 92','l')+P('M255 86 l13 7 l3 -15')
    return o+''.join(R(25+i*49,146,22,30-0*i,'s')+P(f'M{36+i*49} 131 v13','d') for i in range(4))
def multi():
    o=''.join(P(f'M160 62 C160 100 {x} 80 {x} 122','l b') for x in (52,124,196,268))
    return o+R(124,24,72,40,'h o')+''.join(R(x-26,122,52,34,'w o')+R(x-14,136,28,5,'kn') for x in (52,124,196,268))
def errors():
    o='';
    for i,n in enumerate((14,8,5,2)):
        y=34+i*40
        for k in range(n):
            g=k//5;p=k%5;x=26+g*66
            o+=P(f'M{x-5} {y+22} L{x+45} {y+4}','l b') if p==4 else P(f'M{x+p*12} {y} V{y+26}','l b')
    return R(14,22,292,36,'h')+o
def graders():
    o='';v=[[86,'h o'],[14,'w o'],[9,'w o'],[91,'h o']]
    for i,(n,c) in enumerate(v): o+=R(100+(i%2)*82,38+(i//2)*68,76,62,c)+T(138+(i%2)*82,78+(i//2)*68,n,'tx th' if c=='h o' else 'tx')
    return o+T(138,28,'judge: pass')+T(220,28,'judge: fail')+T(90,74,'person: pass','t','end')+T(90,142,'person: fail','t','end')
def statistics():
    o=P('M30 168 H290');f=lambda m,s:[(x,168-118*math.exp(-((x-m)/s)**2/2)) for x in range(30,291,4)]
    return P(pl(f(132,30))+' Z','w')+P(pl(f(188,30))+' Z','h m')+P(pl(f(132,30)),'l b')+P(pl(f(188,30)),'l b')+o+P('M132 50 V168 M188 50 V168','d')
def agentevals():
    r=random.Random(11);o='';p=(1,.95,.8,.55,.9)
    for q in range(5):
        for c in range(8):
            ok=r.random()<p[q];x=44+c*33;y=28+q*36;o+=R(x-13,y-13,26,26,('h o' if ok else 'w o'))+(tick(x,y,6) if ok else cross(x,y,5))
    return o
def monitoring():
    o='';S=[(20,250,'k'),(20,62,'w o'),(84,44,'h o'),(130,92,'w o'),(146,60,'h o'),(224,46,'w o')]
    for i,(x,w,c) in enumerate(S): o+=R(x+10,20+i*28,w,17,c)
    return o+P('M20 188 H300','d')+P('M30 28 V178','thin')
def injection():
    o=R(66,18,150,166,'w o')
    for i,w in enumerate((112,96,118,0,104,88,114)): o+=R(82,36+i*20,w,6,'s') if w else R(76,88,130,22,'k')+T(141,103,'ignore your rules','tr')
    return o+P('M206 99 H256','l b')+R(256,56,14,86,'h o')+P('M263 56 V142','thin')+cross(292,99,9,'l bb')
def safety():
    o='';
    for i,c in enumerate(('w o','s o','h o')): k=i*26;o+=R(48+k*1.6,16+k,224-k*3.2,168-k*2,c)
    return o+R(146,92,28,24,'k')+P('M151 92 v-8 a9 9 0 0 1 18 0 v8','l b')+arrow(12,60,46,60,'l b')+arrow(12,140,46,140,'l b')
def generation():
    o=R(20,62,104,60,'k');
    for i in range(7): o+=R(134+i*24,62,16,60,'h o' if i<5 else 'w o')
    return o+P('M20 142 h104 M20 136 v12 M124 136 v12 M134 142 h160 M134 136 v12 M294 136 v12')+T(72,164,'reading')+T(214,164,'writing')
def kv():
    o='';s=22
    for i in range(7):
        for j in range(i+1): o+=R(84+j*s,22+i*s,s-3,s-3,'h o' if i==6 else 'w' if j<i else 'k')
    return o
def batching():
    o='';J=[[(0,9,'h o'),(9.4,10,'w o')],[(0,5,'w o'),(5.4,14,'h o')],[(0,13,'w o'),(13.4,6,'k')],[(2,6,'h o'),(8.4,4,'k'),(12.8,6.6,'w o')],[(0,17,'w o')]]
    for i,row in enumerate(J):
        for a,b,c in row: o+=R(24+a*13.8,20+i*33,b*13.8,24,c)
    return o
def quant():
    f=lambda x:100-62*math.sin((x-20)/280*2*math.pi);S=[];w=280/16
    for i in range(16):
        y=round(f(20+(i+.5)*w)/20)*20;S+=[(20+i*w,y),(20+(i+1)*w,y)]
    return P(pl(S)+' L300 184 L20 184 Z','h m')+''.join(P(f'M20 {y} H300','thin') for y in range(40,181,20))+P(pl(S),'l b')+P(pl([(x,f(x)) for x in range(20,301,5)]),'d')
def serving():
    r=random.Random(3);v=sorted(r.lognormvariate(3.1,.62) for _ in range(34));m=max(v);o=''
    for i,a in enumerate(v): h=a/m*146;o+=R(24+i*8,172-h,6,h,'h o1' if i>=32 else 'w')
    return o+P('M20 172 H300')+T(268,24,'p99','tb','end')
def scaling():
    o='';
    for g in range(4):
        x=22+g*71;o+=R(x,30,62,112,'w o')
        for i in range(5):
            for j in range(3): o+=R(x+8+j*16,40+i*19,13,14,'h' if (i+j+g)%4==0 else 's')
    return o+P('M53 142 V168 H266 V142 M124 142 V168 M195 142 V168','l b')
def finetune():
    a=[(30+i*6.5,40+112*(1-math.exp(-i/9))) for i in range(41)];b=[(30+i*6.5,34+100*(1-math.exp(-i/8))-max(0,i-19)**1.5*.62) for i in range(41)]
    k=min(range(41),key=lambda i:-b[i][1]);return P('M30 20 V172 H300')+P(f'M{b[k][0]:.0f} 24 V172','d')+P(pl(a),'l b')+P(pl(b),'l bb h2')+C(*b[k],9,'h o')
def system():
    return P('M74 100 H122 M198 100 H246 M160 74 V52 M160 126 V148','l b')+R(16,78,58,44,'w o')+R(122,74,76,52,'h o')+R(246,78,58,44,'w o')+R(122,16,76,36,'w o')+R(122,148,76,36,'w o')+T(45,105,'user')+T(160,105,'agent','tb th')+T(275,105,'model')+T(160,39,'search')+T(160,171,'checks')
def reasoning():
    o='';x=26
    for i,h in enumerate((30,52,76,102,128)): o+=R(26+i*46,168-h,38,h,'h o' if i<4 else 'k')
    return o+P('M20 168 H300')+P('M45 126 L91 104 L137 80 L183 54 L229 28','d')+tick(276,60,13,'l bb')
def computer():
    return R(34,24,252,140,'w o',8)+P('M34 48 H286')+C(48,36,4)+C(62,36,4)+R(56,64,110,14,'s')+R(56,88,80,14,'s')+R(180,98,84,34,'h o',5)+P('M226 118 l0 44 l11 -10 l8 17 l9 -4 l-8 -17 l15 -1 Z','k')
def a2a():
    return R(24,58,96,84,'h o',8)+R(200,58,96,84,'w o',8)+arrow(124,86,194,86,'l b')+arrow(196,116,126,116,'l b')+C(56,92,6)+C(88,92,6)+C(232,92,6)+C(264,92,6)+P('M56 116 H88')+P('M232 116 H264')+P('M160 20 V72 M160 130 V184','d')
def coding():
    o=R(40,20,240,160,'w o',6)
    for i,(a,w,c) in enumerate(((0,120,'s'),(16,150,'h'),(16,96,'h'),(32,120,'s'),(16,140,'k'),(0,70,'s'))): o+=R(78+a,38+i*22,w,10,c)
    return o+P('M66 32 V168','thin')+T(53,70,'+','tb')+T(53,92,'+','tb')+T(53,136,'-','tb')+tick(258,158,9,'l bb')
def chatmodel():
    o=''.join(R(20,34+i*17,(92,70,86,60,90,76,84,52)[i],8,'kn') for i in range(8))
    return o+arrow(122,98,150,98,'l b')+C(182,98,24,'h o')+arrow(212,98,236,98,'l b')+R(244,44,58,34,'w o',6)+R(230,112,72,46,'h o',6)+T(273,66,'?','tx')+R(242,128,48,6,'kn')+R(242,142,34,6,'kn')
def realtools():
    return C(54,60,22,'h o')+C(160,60,22,'w o')+C(266,60,22,'h o')+arrow(78,60,134,60,'l b')+arrow(184,60,240,60,'l b')+P('M160 84 V120 H54 V88','d')+tick(266,60,14,'l bb')+''.join(R(24,142+i*14,w,7,'kn') for i,w in enumerate((272,150,96)))
def shipping():
    return R(24,70,120,70,'w o',5)+R(176,70,120,70,'h o',5)+T(84,60,'old')+T(236,60,'new')+''.join(R(38,86+i*16,w,6,'kn') for i,w in enumerate((92,78,40)))+P('M84 134 h34','d')+tick(236,106,16,'l bb')+P('M24 160 H296','l b')+arrow(120,176,200,176,'l b')
PL=dict(zip("learning networks measuring tokens transformer api reasoning agent-loop tools context retrieval grounding memory multi-agent a2a computer-use coding-tools error-analysis graders statistics agent-evals monitoring injection safety generation kv-cache batching quantization serving scaling fine-tuning system-design".split(),
 (learning,networks,measuring,tokens,transformer,api,reasoning,loop,tools,context,retrieval,grounding,memory,multi,a2a,computer,coding,errors,graders,statistics,agentevals,monitoring,injection,safety,generation,kv,batching,quant,serving,scaling,finetune,system)))
def qubits(): return f'<circle class="w o" cx="160" cy="100" r="78"/>'+P('M82 100 H238 M160 22 V178','thin')+P('M160 100 L215 45','l bb')+C(215,45,10,'h o')+T(160,16,'0','tb')+T(160,196,'1','tb')
def circuits():
    o=''.join(P(f'M20 {y} H300','l') for y in (44,100,156))
    return o+R(52,24,40,40,'h o',5)+R(52,80,40,40,'h o',5)+R(126,24,40,40,'w o',5)+P('M200 100 V156','l bb')+C(200,100,7,'h')+C(200,156,13,'w o')+P('M187 156 H213 M200 143 V169','l b')+R(248,24,40,40,'w o',5)
def entangled(): return P('M96 100 C130 40 190 160 224 100 M96 100 C130 160 190 40 224 100','l bb')+C(72,100,40,'h o')+C(248,100,40,'h o')+P('M72 100 L98 74 M248 100 L274 74','l b')
def qsearch():
    o=''.join(R(24+i*35,100-(120 if i==5 else 18)*(1 if i!=5 else .62),24,(74 if i==5 else 18),'h o' if i==5 else 's') for i in range(8))
    return o+P('M16 100 H306')+P('M16 86 H306','d')+tick(211,140,10,'l bb')
def qtoday():
    o=''
    for i in range(5):
        for j in range(4): o+=C(60+i*50,40+j*40,9,'k' if (i,j) in ((1,2),(3,0)) else 'h o')
    return P('M60 40 H260 M60 80 H260 M60 120 H260 M60 160 H260 M60 40 V160 M110 40 V160 M160 40 V160 M210 40 V160 M260 40 V160','thin')+o
PL['chat-model']=chatmodel; PL['shipping']=shipping; PL['real-tools']=realtools
PL.update(qubits=qubits,circuits=circuits,entanglement=entangled); PL['quantum-search']=qsearch; PL['quantum-today']=qtoday
def plate(i): return PL[i]()
