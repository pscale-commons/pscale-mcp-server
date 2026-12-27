"""The counselling talks, looked at afterwards: who a counsellor's replies lean on, and two plain measures together.

    python lean.py <AnnoMI-full.csv> <labels a> <labels b>
"""
import sys, json, collections, warnings, numpy as np
warnings.filterwarnings('ignore')
import counsel_report as cr
from counsel import talks, chosen, DATA, replies
from scipy.stats import rankdata
rng=np.random.default_rng(77)
T=talks(sys.argv[1]); C=chosen(T); L=cr.losses(np.load(f'{DATA}/counsel.npz'),T,C); own=[x for x in L if x['kind']=='own' and x['who']=='therapist' and x['r']>=3]
ids=[i for i in C if any(x['talk']==i for x in own)]; good=np.array([T[i]['good'] for i in ids]); W=lambda s:len(s.split())
for x in own:
    t=T[x['talk']]['turns']; x['wo']=sum(W(u['text']) for j,u in enumerate(t[:x['r']]) if u['who']=='therapist'); x['wc']=sum(W(u['text']) for j,u in enumerate(t[:x['r']]) if u['who']=='client')
def talk(f): return np.array([f([x for x in own if x['talk']==i]) for i in ids])
def line(name,v,fmt='{:.2f}',up=False):
    (d,lo,hi),auc,g,p=cr.apart(v,good); o=np.nanmean(v[good])-np.nanmean(v[~good]); sh=[(lambda q: np.nanmean(v[q])-np.nanmean(v[~q]))(rng.permutation(good)) for _ in range(5000)]
    print(f'  {name:70} good {fmt.format(g)} poor {fmt.format(p)}  {d:+.2f} [{lo:+.2f}, {hi:+.2f}]  {auc:.0f} in 100  shuffled talks do as well {np.mean(np.abs(sh)>=abs(o)):.4f}')
S=lambda X,k:np.nansum([x[k] if k!='last' else x['back'][0] for x in X])
print('LEANING ON THEMSELVES (looked at afterwards), counsellor replies from the fourth turn on')
line('share of the leaning that is on their own earlier lines',talk(lambda X:S(X,'side')/(S(X,'side')+S(X,'last')+S(X,'before'))))
line('share of the words said so far that were their own',talk(lambda X:np.mean([x['wo']/(x['wo']+x['wc']) for x in X])))
line('leaning on themselves, nats a hundred of their own words',talk(lambda X:100*S(X,'side')/sum(x['wo'] for x in X)))
line('leaning on the client, nats a hundred of the client\'s words',talk(lambda X:100*(S(X,'last')+S(X,'before'))/sum(x['wc'] for x in X)))
v=talk(lambda X:S(X,'side')/(S(X,'side')+S(X,'last')+S(X,'before'))); w=talk(lambda X:np.mean([x['wo']/(x['wo']+x['wc']) for x in X]))
M=lambda k:np.linalg.lstsq(np.column_stack([np.ones(len(k)),good[k],w[k]]),v[k],rcond=None)[0][1]; G,P=np.flatnonzero(good),np.flatnonzero(~good); d=[M(np.concatenate([rng.choice(G,len(G)),rng.choice(P,len(P))])) for _ in range(4000)]
print('  the first, with the second allowed for:',f'{M(np.arange(len(ids))):+.3f} [{np.percentile(d,2.5):+.3f}, {np.percentile(d,97.5):+.3f}]')
# two plain things together, on every talk with a question sorted
q=[tuple(x) for x in json.load(open(f'{DATA}/labels/counsel-ids.json'))]; A,B=(json.load(open(f)) for f in sys.argv[2:4]); kn=collections.defaultdict(list)
for n,(i,r) in enumerate(q,1):
    if A[str(n)]==B[str(n)]!='N': kn[i].append(A[str(n)]=='A')
I=list(kn); g=np.array([T[i]['good'] for i in I]); c=cr.counts(T,I); k=np.array([c[i]['keel'] for i in I]); a=np.array([-np.mean(kn[i]) for i in I]); say=np.array([-np.mean([sum(W(u['text']) for u in T[i]['turns'] if u['who']=='therapist')/sum(W(u['text']) for u in T[i]['turns'])]) for i in I])
auc=lambda v,g:100*np.mean([(x>y)+.5*(x==y) for x in v[g] for y in v[~g]])
def ci(f): 
    G,P=np.flatnonzero(g),np.flatnonzero(~g); d=[f(np.concatenate([rng.choice(G,len(G)),rng.choice(P,len(P))])) for _ in range(1500)]; return f'{f(np.arange(len(I))):.0f} [{np.percentile(d,2.5):.0f}, {np.percentile(d,97.5):.0f}]'
print(f'\nSORTING GOOD FROM POOR, pairs in 100, on the {len(I)} talks with a question sorted ({(~g).sum()} poor)')
for n,f in (("keel's count: the client's words come back",lambda j:auc(k[j],g[j])),('how few questions the counsellor already knows the answer to',lambda j:auc(a[j],g[j])),('how little of the talking the counsellor does',lambda j:auc(say[j],g[j])),('the first two together, ranks added',lambda j:auc(rankdata(k[j])+rankdata(a[j]),g[j])),('all three, ranks added',lambda j:auc(rankdata(k[j])+rankdata(a[j])+rankdata(say[j]),g[j]))): print(f'  {n:62}{ci(f)}')
