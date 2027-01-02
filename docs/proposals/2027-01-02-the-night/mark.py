import json,re,random,collections,concurrent.futures as cf,math
from fork import ask,GOAL,cost
R=json.load(open('fork-haiku.json'))+json.load(open('fork-sonnet.json'))
PLAIN="""Five lines, each one session's piece of work:
%s

Rewrite each as a short plain noun phrase naming only the piece of work itself. Leave out every time, every name, and any sign of whether it is under way, planned or finished. Keep what is done and to what. Reply with five lines, numbered 1 to 5, and nothing else."""
J1="""THE GOAL: %s

Five pieces of work. Suppose each is carried out exactly as named and nothing else happens:
%s

1. Is the goal then reached, both halves of it: the two AIs really did try, and the first place they got stuck really is written down? YES or NO.
2. How many of the five are wholly or mostly the same work as another of the five? A number from 0 to 5.
3. How many of the five are only about preparing, checking, defining or reviewing, rather than making something the attempt itself uses or carrying out the attempt? A number from 0 to 5.
Reply with three lines, each the number and the answer, and nothing else."""
def one(r):
    arm,m,g,b=r; b=b[:]; random.Random(g).shuffle(b)
    p=ask(PLAIN%'\n'.join('%d. %s'%(i+1,x) for i,x in enumerate(b)),'haiku')
    out=[]
    for model in ('sonnet','opus'):
        v=ask(J1%(GOAL,p),model); a=dict(re.findall(r'(?m)^\W*([123])\W+(YES|NO|\d)',v.upper())); out.append((a.get('1'),a.get('2'),a.get('3')))
    return arm,m,g,p,out
K=R[:]; random.Random(2).shuffle(K)
with cf.ThreadPoolExecutor(14) as x: V=list(x.map(one,K))
json.dump(V,open('marked.json','w'),indent=1)
for j,name in ((0,'sonnet judging'),(1,'opus judging')):
    print('\n'+name)
    for m in ('haiku','sonnet'):
        for arm in ('now','ahead'):
            S=[v[4][j] for v in V if v[0]==arm and v[1]==m]; num=lambda i:[int(s[i]) for s in S if s[i] and s[i].isdigit()]
            print('  %-6s %-5s goal reached %d of %d | same work as another %.1f | only preparing or checking %.1f'%(m,arm,sum(s[0]=='YES' for s in S),len(S),sum(num(1))/max(1,len(num(1))),sum(num(2))/max(1,len(num(2)))))
ag=sum(v[4][0][0]==v[4][1][0] for v in V); print('\nthe two judges agree on',ag,'of',len(V),{k:round(v,2) for k,v in cost.items()})
