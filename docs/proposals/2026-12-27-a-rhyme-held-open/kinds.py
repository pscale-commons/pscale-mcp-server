"""How common words are really used: the share of each word's uses as noun, verb, adjective, adverb, preposition, pronoun..."""
import collections, json, os, re, time
from concurrent.futures import ProcessPoolExecutor
import pyarrow.parquet as pq
ROOT=os.environ.get('RHYME_DIR','rhyme')
MAP=[('NN','noun'),('VB','verb'),('MD','verb'),('JJ','adjective'),('RB','adverb'),('IN','preposition'),('TO','preposition'),('PRP','pronoun'),('WP','pronoun'),('DT','article'),('CC','joining'),('CD','number')]
def kind(tag): return next((k for p,k in MAP if tag.startswith(p)),'other')
def count(text):
    from textblob.en import tag
    c=collections.Counter()
    for para in text:
        try:
            for w,t in tag(para,tokenize=True):
                if re.fullmatch(r"[a-z]{2,}",w): c[w,kind(t)]+=1      # lower case only: names stay out
        except Exception: pass
    return c
if __name__=='__main__':
    t0=time.time(); paras=[t.replace(' @-@ ','-').replace(' @,@ ',',') for t in pq.read_table(f'{ROOT}/data/wikitext/test.parquet')['text'].to_pylist() if len(t)>80 and not t.startswith(' =')]
    for b in (2303,2304,1019,5720,18338,70950,3167,3168):
        s=open(f'{ROOT}/data/gutenberg/{b}.txt',encoding='utf8',errors='replace').read().replace('\r',''); a,e=s.find('*** START'),s.find('*** END')
        paras+=[re.sub(r'\s+',' ',p.replace('_','')) for p in re.split(r'\n\s*\n',s[a:e]) if len(p)>40]
    n=len(paras); parts=[paras[i::16] for i in range(16)]
    with ProcessPoolExecutor(4) as ex: C=sum(ex.map(count,parts),collections.Counter())
    words=collections.defaultdict(dict)
    for (w,k),v in C.items(): words[w][k]=v
    json.dump(words,open(f'{ROOT}/data/kinds.json','w'))
    tot={w:sum(v.values()) for w,v in words.items()}; print(n,'passages',sum(tot.values()),'words tagged in',round(time.time()-t0),'s;',sum(x>=5 for x in tot.values()),'words seen five times or more')
    for w in ('hill','light','depart','burn','bright','slowly','under','heart','fall','save'): print('  ',w,{k:round(v/tot[w],2) for k,v in sorted(words[w].items(),key=lambda x:-x[1])} if w in words else 'not seen')
