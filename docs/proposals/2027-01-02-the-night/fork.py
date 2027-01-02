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
def group(j):
    arm,m,g=j; board=[]
    for k in range(5):
        seat='%04x'%((g*977+k*131+17)*2654435761%65536)
        lines=sorted(board) if arm=='ahead' else board
        t=(AHEAD if arm=='ahead' else NOW)%(seat,GOAL,'\n'.join(lines) or '(nothing yet)',T[k],L[k],L[k])
        s=ask(t,m).split('\n')[0].strip().strip('"\'`*')[:260]; board.append(s)
    return arm,m,g,board
if __name__=='__main__':
    m=sys.argv[1]; n=int(sys.argv[2]); J=[(arm,m,g) for g in range(n) for arm in ('now','ahead')]
    with cf.ThreadPoolExecutor(20) as x: R=list(x.map(group,J))
    json.dump(R,open('fork-%s.json'%m,'w'),indent=1); print(m,len(R),{k:round(v,2) for k,v in cost.items()})
    for arm in ('now','ahead'):
        for r in R:
            if r[0]==arm and r[2]<2: print('\n',arm,m,r[2]); [print('   ',l) for l in (sorted(r[3]) if arm=='ahead' else r[3])]
