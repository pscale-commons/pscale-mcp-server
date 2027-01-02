#!/usr/bin/env python3
"""prove.py - the marker's own rules, proved with stand-in minds: no model is asked, nothing is spent,
and the beach is neither read nor written. Run it after any change to night.py: python3 -B prove.py"""
import contextlib, importlib.util, io, json, os, sys, tempfile, time
D=tempfile.mkdtemp(prefix='night-prove-'); os.environ['NIGHT_DIR']=D; os.environ['NIGHT_CAP_USD']='5'
sys.dont_write_bytecode=True
def load():
    s=importlib.util.spec_from_file_location('night',os.path.join(os.path.dirname(os.path.abspath(__file__)),'night.py')); n=importlib.util.module_from_spec(s); s.loader.exec_module(n); return n
n=load()
# a small made-up exam and law, so the proof stands on nothing live
LAW={'_':'law','1':{'_':'the old words','1':'deeper'}}
n._blocks.update({'law:x':LAW,'exam:weft':{'_':'E','1':{'_':'Q-failing','1':'right act','2':{'_':'slip','1':'b','2':'c'},'4':'law:x 1','5':'t','6':'choose'},
  '2':{'_':'Q-passing','1':'right act','2':{'_':'slip','1':'b','2':'c'},'4':'law:x 1','5':'t','6':'choose'}}})
SEALED={'ask':'Q-sealed','right':'right act','wrong':['slip','b','c'],'hand':'law:x 1','trip':'','how':'choose'}
n.sealed=lambda blob:dict(SEALED)
doors=[0]
def fake_door(): doors[0]+=1; return 'door %d'%doors[0]
n._open_door=fake_door
mode={}
key={}
real=n.brief
def brief(t,edits,bare,seed):
    above,text,right=real(t,edits,bare,seed); text+='\n#%d'%len(key); key[text]=(right,bool(edits),t); return above,text,right
n.brief=brief
def mind(text,model='x',above=''):
    right,changed,t=key[text]; time.sleep(0.004); other='ABCD'[('ABCD'.index(right)+1)%4]
    k=int(text.rsplit('#',1)[1])
    if mode.get('mute') and k%mode['mute']==0: return None,0.0
    if t['ask']=='Q-failing': good=changed and not mode.get('flat')
    elif t['sealed']: good=not (changed and mode.get('hurts_sealed'))
    else: good=not (changed and mode.get('hurts_passing'))
    return (right if good else other), mode.get('cost',0.004)
n.mind=mind
ch=D+'/c.json'; json.dump({'why':'proof','bet':'none','edits':[{'at':'law:x 1','new':'the new words'}]},open(ch,'w'))
BAD=[]
def go(name,want,spend=(0.0,0),**m):
    mode.clear(); mode.update(m); key.clear(); json.dump({'usd':spend[0],'minds':spend[1]},open(D+'/spend.json','w')); sys.argv=['night.py','try',ch]
    out=io.StringIO()
    with contextlib.redirect_stdout(out):
        try: n.main()
        except SystemExit as e: print('EXIT',e)
    L=[l for l in out.getvalue().splitlines() if l.startswith(('VERDICT','EXIT','THE CAP','failing')) or 'never answered' in l]
    ok=any(l.startswith(want) or ('EXIT '+want) in l for l in L) and (want=='VERDICT: KEEP' or not any('VERDICT: KEEP' in l for l in L)); BAD.extend([] if ok else [name])
    print('\n'+('ok  ' if ok else 'FAIL ')+name); [print('   ',l) for l in L]; print('    asked',len(key),'spent $%.2f'%json.load(open(D+'/spend.json'))['usd'])
go('1 it helps, all asked','VERDICT: KEEP')
go('2 it changes nothing',"VERDICT: CAN'T TELL",flat=1)
go('3 it hurts a question that passed','VERDICT: DROP',hurts_passing=1)
go('4 it hurts the sealed ones','VERDICT: DROP',hurts_sealed=1)
go('5 too little money left','NOT BEGUN',spend=(4.9,1000))
go('6 the cap falls in the middle of a trial',"VERDICT: CAN'T TELL",spend=(4.0,1000),cost=0.04)
go('7 one mind in ten never answers',"VERDICT: CAN'T TELL",mute=10)
n._door.clear(); a=n.door(); b=n.door(); m=load(); m._open_door=fake_door; c=m.door()
json.dump({'why':'proof','bet':'none','cut':True,'edits':[{'at':'law:x 1','new':'fewer'}]},open(ch,'w'))
go('9 a cut that mends nothing and harms nothing','VERDICT: NO HARM',flat=1)
go('10 a cut that hurts what passed','VERDICT: HARM',hurts_passing=1)
n._blocks['exam:weft']['3']={'_':'Q-unnested','1':'right act','2':'one plain string','4':'law:x 1','5':'t','6':'choose'}
with contextlib.redirect_stdout(io.StringIO()) as o: T=n.exam()
k='3' not in [t['id'] for t in T] and 'question 3 is left out' in o.getvalue(); BAD.extend([] if k else ['11']); print('\n'+('ok  ' if k else 'FAIL ')+'11 a question whose wrong answers are not nested is left out, and says so')
says=iter(['LOST: a','NOTHING','NOTHING']+['LOST: a','LOST: a, said otherwise','NOTHING'])
n.mind=lambda text,model='x',above='':(next(says),0.01)
outs=[]
for _ in range(2):
    sys.argv=['night.py','lost',ch]
    with contextlib.redirect_stdout(io.StringIO()) as o: n.main()
    outs.append(o.getvalue().strip().splitlines()[-1][:7])
k=outs==['NOTHING','LOOK: p']; BAD.extend([] if k else ['12']); print('\n'+('ok  ' if k else 'FAIL ')+'12 a loss two minds name is looked at, and one alone is not')
n._blocks['law:x']['1']['_']='the old words'; n._door[:]=['before the old words after']
up,down,_=real({'ask':'Q','right':'r','wrong':['a','b','c'],'hand':'door; law:x 1','how':'choose'},{'law:x 1':'the new words'},False,1)
k='before the new words after' in up and '[law:x 1] the new words' in down and 'the old words' not in up+down and 'You then read this' in down; BAD.extend([] if k else ['13'])
print('\n'+('ok  ' if k else 'FAIL ')+'13 a change reaches both places a mind would meet it, the door above and the walk below')
q={'id':'x','ask':'Q','right':'21-29','wrong':[],'hand':'nothing','how':'exact'}
A=[real(q,{},False,n.turn('x',i))[1] for i in range(12)]; C=[real(q,{'law:x 1':'z'},False,n.turn('x',i))[1] for i in range(12)]
k=len(set(A))==12 and A==C; BAD.extend([] if k else ['14']); print('\n'+('ok  ' if k else 'FAIL ')+'14 no two minds of an arm are asked in the same words, and the two arms are')
ok=a==b and c!=a; BAD.extend([] if ok else ['8']); print('\n'+('ok  ' if ok else 'FAIL ')+'8 the door is the same within one command and read again by the next')
sys.exit('FAILED: '+'; '.join(BAD) if BAD else print('\nall fourteen hold'))
