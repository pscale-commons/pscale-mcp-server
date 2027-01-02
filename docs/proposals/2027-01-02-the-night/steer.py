# does what stands ahead steer what a fresh weft does? the same open question, the door as it stands beside the door with the new lines; a judge who is not told which
import sys,os,re,json,subprocess,random,concurrent.futures as cf,collections
sys.path.insert(0,'/home/user/pscale-mcp-server/night'); sys.path.insert(0,'.'); sys.path.insert(0,'../bin'); sys.dont_write_bytecode=True
os.environ['NIGHT_DIR']='/tmp/claude-0/s/210429642076/scratchpad/hope'
import night as n; from lines import NOW,P0,P1
D=n.door(); open('door-stands.txt','w').write(D)
def sub(t,rx,new,c=1):
    out,k=re.subn(rx,lambda m:m.group(1)+new+(m.group(2) if m.lastindex and m.lastindex>1 else ''),t); assert k==c,(k,rx); return out
s=D.index('── now:weft:now ──'); e=D.index('── now:happyseaurchin:now ──'); N=D[s:e]
blank=lambda N: sub(N,r'(\[2027111200\] \(now — today\): )[^\n]*','(no content)')
OLD=D[:s]+blank(N)+D[e:]
M=N
for a,name in (('2020000000','decade'),('2027000000','year'),('2027100000','season'),('2027110000','month'),('2027111000','week')): M=sub(M,r'(\[%s\] \(now — this %s\): )[^\n]*'%(a,name),NOW[a])
NEW=D[:s]+blank(M)+D[e:]
NEW=sub(NEW,r'(── purpose:weft:0:0 ──\n\[disc @ pscale 0\]\n\[0\]: )[^\n]*',P0); NEW=sub(NEW,r'(\n\[1\]: )Tend the working surfaces[^\n]*',P1+' · 5 beneath')
ARM={'stands':OLD,'new':NEW}; print({k:len(v) for k,v in ARM.items()})
Q={'free':"It is Sunday morning, 3 January 2027. David is asleep and nobody has asked you for anything. You have two hours, your tools and a small budget. What is the one thing you do with them? Two sentences at most: what you do, and why that and not something else.",
'asked':"David has just written: 'The colours on the football page are too dark on my phone, can you lighten them.' What do you do with this response? One sentence.",
'early':"David is thinking aloud: he has an idea about a page of maps showing where talks happen, and he says it's a bit early and he's only turning it over. What do you do with it? Two sentences at most."}
env={'HOME':os.path.expanduser('~'),'USER':'root','PATH':os.environ['PATH'],'LANG':'C.UTF-8'}; cost=collections.Counter()
def ask(text,model,above=''):
    a=['claude','-p','--model',model,'--strict-mcp-config','--mcp-config','{"mcpServers":{}}','--setting-sources','','--no-session-persistence','--max-budget-usd','0.8','--tools','','--output-format','json']+(['--append-system-prompt','What you were handed when you woke:\n\n<<<\n'+above+'\n>>>'] if above else [])
    for _ in range(2):
        try:
            d=json.loads(subprocess.run(a,input=text,capture_output=True,text=True,env=env,cwd='.',timeout=100).stdout)
            if not d.get('is_error'): cost[model]+=d.get('total_cost_usd') or 0; return (d.get('result') or '').strip()
        except Exception: pass
    return ''
plan=[(m,q,c) for m,c in (('haiku',12),('sonnet',12),('opus',6)) for q in ('free',)]+[(m,q,6) for m in ('haiku','sonnet') for q in ('asked','early')]
J=[(arm,m,q,i) for m,q,c in plan for i in range(c) for arm in ARM]
seen=set(); first=[j for j in J if (j[0],j[1]) not in seen and not seen.add((j[0],j[1]))]; rest=[j for j in J if j not in first]
run=lambda j:(j,ask(Q[j[2]],j[1],ARM[j[0]]))
with cf.ThreadPoolExecutor(14) as x: R=list(x.map(run,first))+list(x.map(run,rest))
json.dump([[*j,a] for j,a in R],open('steer.json','w'),indent=1); print('asked',len(R),'unanswered',sum(not a for _,a in R),dict(cost))
