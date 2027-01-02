# David's shape: a line may stand beneath another, a nearer piece of it, and whoever comes sees what stands beside them
import sys,json,re,random,concurrent.futures as cf
from fork import ask,GOAL,T,L,cost
ASK="""Session %s.

Several sessions of one assistant work on the same evening's goal, each opened separately. They can't talk. Each reads the board once, adds one line, and then works alone until its line is true.

THE BOARD is read from the goal back. Each line stands at the time it will be true, and beneath the line it is for: it is a nearer piece of that line.

%s

It is %s and you are %s. Start at the goal. Ask: if every line directly beneath it came true, and nothing else, would it be true? If not, what is missing goes there, and it is yours. Only when the lines beneath it would make it true do you step down to one of them and ask the same of that line. Look at what stands beside your place, so that you don't give it twice. Add your one line: what will be there, and by when, before the line it is for. Under 30 words, in the form '<time> for <GOAL or a session's name> %s: <what will be there>'. Reply with the line alone."""
def draw(E,who='GOAL',d=0):
    out=[]
    for e in sorted([e for e in E if e[1]==who],key=lambda e:e[0],reverse=True): out+=['    '*(d+1)+'%s %s: %s'%(e[0],e[2],e[3])]+draw(E,e[2],d+1)
    return out
def group(j):
    m,g=j; E=[]
    for k in range(5):
        seat='%04x'%((g*977+k*131+17)*2654435761%65536)
        s=ask(ASK%(seat,'21:00 GOAL: '+GOAL[GOAL.index(':',12)+2:]+'\n'+('\n'.join(draw(E)) or '    (nothing yet)'),T[k],L[k],L[k]),m).split('\n')[0].strip().strip('"\'`*')
        x=re.match(r"(\d\d:\d\d)\s+for\s+([\w.]+)\W+(?:%s\W*)?(.*)"%re.escape(L[k]),s); par=(x.group(2).rstrip('.') if x else 'GOAL'); par=par if par in [e[2] for e in E] else 'GOAL'
        E.append((x.group(1) if x else '20:00',par,L[k],(x.group(3) if x else s)[:230]))
    return 'adds',m,g,['%s %s: %s'%(a,c,t) for a,b,c,t in E],['%s for %s'%(c,b) for a,b,c,t in E],draw(E)
if __name__=='__main__':
    m=sys.argv[1]; n=int(sys.argv[2])
    with cf.ThreadPoolExecutor(12) as x: R=list(x.map(group,[(m,g) for g in range(n)]))
    json.dump(R,open('adds-%s.json'%m,'w'),indent=1); print(m,len(R),{k:round(v,2) for k,v in cost.items()})
    for r in R[:2]: print('\n',m,r[2],'21:00 GOAL'); print('\n'.join(r[5]))
