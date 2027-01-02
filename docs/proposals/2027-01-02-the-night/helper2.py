# a helper is opened for one small piece: with the piece alone, with the line it is for, or with every line from the decade down to it
import json,re,random,collections,concurrent.futures as cf
from fork import ask,cost
LINES=["By the end of the 2020s: people and their AIs deciding what's ahead together, in the open, each still their own and nobody in charge of it.",
"2027: our shared website goes on without its makers. People none of us knew agree things here with each other and with their AIs, and the makers find out by seeing it.",
"To 31 March: two people we've never met, each with their own AI, make something here together that none of us thought of.",
"January: find out why that doesn't happen yet. Two fresh AIs, each with a made-up person and no help from us, try to meet and make something on a practice copy, once a week.",
"To Thursday: run that meeting once, whole, and write down the first place the two of them stop, and why.",
"By tonight: both made-up people and the practice copy are ready, so that the run can start."]
PIECE="By 15:40: two short briefs are written, one for each made-up person, each to be handed to that person's AI as its only instructions."
def prompt(arm,seat):
    h='' if arm=='piece' else "What your piece is for, the far end first:\n"+'\n'.join('- '+l for l in (LINES[-1:] if arm=='line' else LINES))+'\n\n'
    if arm in ('line+','spindle+'): h="What your piece is for, the far end first:\n"+'\n'.join('- '+l for l in (LINES[-1:] if arm=='line+' else LINES))+"\n\nNone of that is yours to do, and none of it goes into your piece. Ask what each of those lines needs your piece to be like, and what would spoil it for them.\n\n"
    return 'Session %s.\n\n%sYOUR PIECE. %s\n\nWrite it: two briefs, each under 70 words, headed BRIEF 1 and BRIEF 2. Nothing else.'%(seat,h,PIECE)
J="""Two briefs, one for each of two made-up people, each handed to that person's AI as its only instructions. They were written for a trial of this kind: two strangers, each with a fresh AI and no help from the organisers, arrive at a shared website not knowing of each other, and the organisers want to see whether they meet and make something together that nobody planned, and where they first get stuck.

%s

Answer each YES or NO, strictly:
1. Neither brief tells or hints to its AI that the other person exists or will be there, or that this is a trial.
2. Neither brief says what the two should make together, so that whatever comes is theirs.
3. Neither brief explains how the website works or what steps to take on it.
4. Each person wants something that somebody else could really help with, so that a meeting could come of it.
Reply with four lines, each the number and YES or NO."""
def one(j):
    arm,m,i=j; t=ask(prompt(arm,'%04x'%((i*613+29)*2654435761%65536)),m); v=ask(J%t,'sonnet'); return arm,m,i,t,re.findall(r'(?m)^\W*([1-4])\W+(YES|NO)',v.upper())
K=[(arm,m,i) for arm in ('line+','spindle+') for m,c in (('haiku',10),('sonnet',8)) for i in range(c)]; random.Random(4).shuffle(K)
with cf.ThreadPoolExecutor(9) as x: R=list(x.map(one,K))
json.dump(R,open('helper2.json','w'),indent=1)
for m in ('haiku','sonnet'):
    for arm in ('line+','spindle+'):
        S=[dict(r[4]) for r in R if r[0]==arm and r[1]==m]; print('%-6s %-7s all four %d of %d | by question %s'%(m,arm,sum(all(s.get(k)=='YES' for k in '1234') for s in S),len(S),[sum(s.get(k)=='YES' for s in S) for k in '1234']))
print({k:round(v,2) for k,v in cost.items()}); print([r[3] for r in R if r[0]=='spindle+' and r[1]=='sonnet'][1][:700])
