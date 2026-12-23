import { up, down, bsp, publish, signedTools, BEACH } from './rig-pool.js';
import { loadBlock } from '../src/db.js';
import { counted, path, type List } from './chain.js';
const row = (a: string, b: any) => console.log('  ' + a.padEnd(64) + b);
const P = ['david', 'matt', 'julie', 'dwayne', 'alex', 'sam', 'weft', 'spammer'],
  K: any = Object.fromEntries(P.map((h) => [h, `the word of ${h}`]));
await up();
try {
  const S = signedTools();
  const B = async (h: string, p: any) => S('bsp', h, K[h], { agent_id: BEACH, ...p }).catch((e: any) => 'refused: ' + e.message);
  for (const h of P) {
    await bsp(h, { block: `passport:${h}`, content: { _: h }, new_lock: K[h] });
  }
  const V = 'a person I know and answer for';
  const next: any = {};
  const names = async (a: string, b: string, word: string) => {
    if (!next[a]) {
      next[a] = 1;
      await B(a, {
        block: `couplet:${a}`,
        content: { _: `${a}'s couplets`, '1': { _: `${b} · ${b} · couplet`, '1': 'read to 0', '2': word } },
        new_lock: 'vault',
      });
      return '1';
    }
    next[a]++;
    await B(a, { block: `couplet:${a}`, append: true, content: { _: `${b} · ${b} · couplet`, '1': 'read to 0', '2': word } });
    return String(next[a]);
  };
  const both = async (a: string, b: string) => [await names(a, b, V), await names(b, a, V)];
  const dm = await both('david', 'matt');
  await both('david', 'julie');
  await both('matt', 'dwayne');
  await both('dwayne', 'alex');
  await both('julie', 'dwayne');
  const ms = await both('matt', 'sam');
  await names('david', 'weft', 'an agent of mine');
  await names('weft', 'david', 'an agent of his'); // a couplet with an agent: it works as a line, it vouches for nobody
  await names('spammer', 'david', V); // someone writes themselves in
  const read = async () => {
    const L: Record<string, List> = {};
    for (const h of P) {
      const b: any = (await loadBlock(BEACH, `couplet:${h}`))?.block;
      if (!b) continue;
      L[h] = {};
      for (const k of '123456789') if (b[k]?._) L[h][b[k]._.split(' · ')[1]] = { vouched: String(b[k]['2'] ?? '').startsWith(V) };
    }
    return L;
  };
  let by = counted(await read(), 'david');
  row('counted, from the lists alone:', Object.keys(by).join(', '));
  row('how Alex is counted:', path(by, 'alex'));
  row("the agent's couplet:", 'weft' in by ? 'COUNTED' : 'stands as a private line, counts for nobody');
  row('the one who wrote themselves in:', 'spammer' in by ? 'COUNTED' : "not counted, since David's list doesn't name them");
  row(
    "can the spammer add a line to David's list?",
    (await B('spammer', { block: 'couplet:david', append: true, content: { _: 'x · spammer · couplet', '2': V } })).split('\n')[0].slice(0, 70),
  );
  const w = await B('david', { block: 'couplet:david', spindle: `${dm[0]}.2`, content: 'taken back 2026-12-23' });
  row('David takes back his word for Matt, one line:', w.split('\n')[0]);
  by = counted(await read(), 'david');
  row('counted now:', Object.keys(by).join(', '));
  row('  Matt stays while Dwayne, counted through Julie, still answers for him:', path(by, 'matt'));
  by = counted(await read(), 'david', new Set(['matt']));
  row('the keeper sets Matt aside:', Object.keys(by).join(', '));
  row('  Sam came in only through Matt:', 'sam' in by ? 'still counted' : 'out too, until someone counted answers for him');
  row('  Dwayne and Alex came in another way:', path(by, 'alex'));
} finally {
  down();
}
