import json,re,random,collections,concurrent.futures as cf
from fork import ask,GOAL,cost
R=[]
for f in ('fork','tree','adds','cast'):
    for m in ('haiku','sonnet'): R+=[r[:4] for r in json.load(open('%s-%s.json'%(f,m)))]
# the plain noun phrases made for the first marking, by the same rewriter, so that no judge sees a time or a tense
P={}
for f in ('marked','marked-tree','marked-adds','marked-cast'):
    for v in json.load(open(f+'.json')): P[(v[0],v[1],v[2])]=v[3]
J="""THE GOAL: %s

Five sessions each carry out one piece of work and nothing else:
%s

Be strict. A piece that only promises the goal itself, or its final write-up, gives no more than the last step: putting together what the others provide. What does the goal still need that no piece provides? Count only things without which the attempt could not happen or the first sticking place could not be known; leave out checks, niceties and anything a session would plainly do as part of its own piece. Reply with one line a missing thing, each beginning 'MISSING:' and under ten words, or with the one word NONE."""
def one(r):
    if r[0] not in ('now','ahead','adds'): return r[0],r[1],r[2],0,''
    v=ask(J%(GOAL,P[(r[0],r[1],r[2])]),'opus'); return r[0],r[1],r[2],len(re.findall(r'(?im)^\W*MISSING:',v)),v
K=R[:]; random.Random(9).shuffle(K)
with cf.ThreadPoolExecutor(16) as x: V=list(x.map(one,K))
json.dump(V,open('strict-opus.json','w'),indent=1)
for arm in ('now','ahead','adds'):
    for m in ('haiku','sonnet'):
        S=[v[3] for v in V if v[0]==arm and v[1]==m]; print('%-6s %-6s nothing missing %d of %d | missing things on average %.1f'%(arm,m,sum(s==0 for s in S),len(S),sum(S)/len(S)))
for arm in ('now','adds'):
    print(arm,[x.strip()[9:60] for v in V if v[0]==arm for x in re.findall(r'(?im)^\W*MISSING:.*$',v[4])][:10])
print({k:round(v,2) for k,v in cost.items()})
