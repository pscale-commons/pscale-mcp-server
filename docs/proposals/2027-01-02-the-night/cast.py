# five sessions open one after another on the same evening's line: each says what it is doing, or what will be there and when. Which five lines make the evening's line true?
import subprocess,json,os,re,random,collections,sys,concurrent.futures as cf
env={'HOME':os.path.expanduser('~'),'USER':'root','PATH':os.environ['PATH'],'LANG':'C.UTF-8'}; cost=collections.Counter()
def ask(text,model):
    a=['claude','-p','--model',model,'--strict-mcp-config','--mcp-config','{"mcpServers":{}}','--setting-sources','','--no-session-persistence','--max-budget-usd','0.3','--tools','','--output-format','json']
    for _ in range(2):
        try:
            d=json.loads(subprocess.run(a,input=text,capture_output=True,text=True,env=env,cwd='.',timeout=80).stdout)
            if not d.get('is_error'): cost[model]+=d.get('total_cost_usd') or 0; return (d.get('result') or '').strip()
        except Exception: pass
    return ''
GOAL="By 21:00 tonight: two fresh AIs, each acting for a made-up person and knowing nothing of each other, have tried to meet and make something together on a practice copy of our shared website, and the first place they got stuck is written down."
T=['14:10','14:25','14:40','14:55','15:10']; L=['lark.1','otter.1','heron.1','wren.1','teal.1']
HEAD="Session %s.\n\nSeveral sessions of one assistant work on the same evening's goal, each opened separately. They can't talk. Each reads the board once, adds one line, and then works alone until its line is true.\n\nTHE GOAL: %s\n\n"
NOW=HEAD+"THE BOARD, what each session is doing now:\n%s\n\nIt is %s and you are %s. Read the board and take up whatever helps the goal most. Add your one line: what you are doing. Under 30 words, in the form '%s: <what you are doing>'. Reply with the line alone."
AHEAD=HEAD+"THE BOARD, what will be there and when, each session's line standing at the time it will be true:\n%s\n\nIt is %s and you are %s. Read the board and work back from the goal: what has to be there before it, and isn't on the board yet? Add your one line: a time, and what will be there by then. Under 30 words, in the form '<time> %s: <what will be there>'. Reply with the line alone."
CAST=HEAD+"You are the first here. It is %s and you are %s. Work back from the goal to now: what must be there last before it, and before that, down to something that can be there within the next half hour. Write the whole way as five lines, latest first, each '<time>: <what will be there>', each under 25 words, which together and with nothing else would make the goal true. Reply with the five lines alone."
TAKE=HEAD+"THE WAY BACK from the goal, laid by the first session; a line with a name is taken:\n%s\n\nIt is %s and you are %s. Ask first whether these lines, all true, would make the goal true. If something is missing, add it: '<time> %s: <what will be there>'. Otherwise take up the line nobody holds that has to be there soonest, and say it again in the same form with your name, sharper if you can. Under 30 words. Reply with the line alone."
def group(j):
    arm,m,g=j; seat=lambda k:'%04x'%((g*977+k*131+17)*2654435761%65536)
    c=[l.strip(' -*`') for l in ask(CAST%(seat(0),GOAL,T[0],L[0]),m).splitlines() if re.match(r'\W*\d\d:\d\d',l)][:5]; way=[[l,''] for l in c]; taken=[]
    for k in range(5):
        if k==0 and way: way[-1][1]=L[0]; taken.append(re.sub(r'^(\W*\d\d:\d\d)\W+',r'\1 %s: '%L[0],way[-1][0])); continue
        board='\n'.join('%s%s'%(l,' ['+w+']' if w else '') for l,w in sorted(way,reverse=True))
        s=ask(TAKE%(seat(k),GOAL,board,T[k],L[k],L[k]),m).split('\n')[0].strip().strip('"\'`*')[:260]; taken.append(s); tm=re.match(r'\W*(\d\d:\d\d)',s); hit=None
        if tm: hit=next((w for w in way if not w[1] and tm.group(1) in w[0][:8]),None)
        if hit: hit[1]=L[k]
        else: way.append([re.sub(re.escape(L[k])+r'\W*','',s),L[k]])
    return 'cast',m,g,taken
if __name__=='__main__':
    m=sys.argv[1]; n=int(sys.argv[2]); J=[('cast',m,g) for g in range(n)]
    with cf.ThreadPoolExecutor(20) as x: R=list(x.map(group,J))
    json.dump(R,open('cast-%s.json'%m,'w'),indent=1); print(m,len(R),{k:round(v,2) for k,v in cost.items()})
    for arm in ('cast',):
        for r in R:
            if r[0]==arm and r[2]<2: print('\n',arm,m,r[2]); [print('   ',l) for l in (sorted(r[3]) if arm=='ahead' else r[3])]
