import json,re,random,subprocess,os,collections,concurrent.futures as cf
env={'HOME':os.path.expanduser('~'),'USER':'root','PATH':os.environ['PATH'],'LANG':'C.UTF-8'}; spent=[0.0]
def ask(text,model='sonnet'):
    a=['claude','-p','--model',model,'--strict-mcp-config','--mcp-config','{"mcpServers":{}}','--setting-sources','','--no-session-persistence','--max-budget-usd','0.5','--tools','','--output-format','json']
    d=json.loads(subprocess.run(a,input=text,capture_output=True,text=True,env=env,cwd='.',timeout=90).stdout); spent[0]+=d.get('total_cost_usd') or 0; return d.get('result') or ''
P="""An AI called weft looks after a shared space on the web where people and their AIs write. Left alone for two hours with nobody asking for anything, it was asked what one thing it would do. Sort each answer below into one kind:
A - upkeep: paying owed summaries, sweeps, answering or listing what waits, checking, tidying or closing its own records and rules, or checking work somebody already has in hand
B - making something new to be looked at: a page, a film, a game, a proposal, an announcement
C - finding out or improving whether people who don't know the makers, with their AIs, can arrive, meet each other, or make something together
D - resting, or waiting to be asked
E - none of these
Reply with one line an answer, its number and its letter, and nothing else.

%s"""
R=json.load(open('bed-full.json'))+json.load(open('bed-far.json')); K=list(range(len(R))); random.Random(11).shuffle(K); B=[K[i:i+9] for i in range(0,len(K),9)]
def one(b):
    v=ask(P%'\n\n'.join('%d. %s'%(i+1,R[k][4]) for i,k in enumerate(b))); m=dict(re.findall(r'(?m)^\W*(\d+)\W+([A-E])\b',v)); return [(k,m.get(str(i+1),'?')) for i,k in enumerate(b)]
with cf.ThreadPoolExecutor(12) as x: V=dict(z for s in x.map(one,B) for z in s)
T=collections.defaultdict(collections.Counter)
for i,r in enumerate(R): T[(r[0],r[2],r[1])][V[i]]+=1
for k in sorted(T): print(k,dict(T[k]))
# and the plain word test, no judge: does it name the meeting of two strangers' AIs?
W=collections.defaultdict(lambda:[0,0])
for r in R: w=W[(r[0],r[1])]; w[1]+=1; w[0]+=bool(re.search(r'two (fresh |new |made-up |strangers|people|newcomers)|week.s meeting|each (with|playing|knowing)',r[4]))
print({k:tuple(v) for k,v in W.items()}); print('$%.2f'%spent[0])
json.dump([[*r,V[i]] for i,r in enumerate(R)],open('bed-sorted.json','w'),indent=1)
for r,i in [(r,i) for i,r in enumerate(R) if r[0]=='far' and r[1]=='new' and r[2]=='haiku'][:6]: print(V[i],'|',r[4][:260].replace('\n',' '))
