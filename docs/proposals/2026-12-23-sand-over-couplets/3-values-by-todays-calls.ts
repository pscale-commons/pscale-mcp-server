// SAND WITH VALUES, USING ONLY CALLS A CLAUDE CAN MAKE TODAY (bsp and the room), each as its own signed connector. No router change, no signatures.
import { up, down, bsp, publish, signedTools, pool, BEACH } from './rig-pool.js';
import { loadBlock } from '../src/db.js';
import { sqClosed } from './sq.js';
const row = (a: string, b: any) => console.log('  ' + a.padEnd(60) + b);
const P = ['mattr', 'davidr', 'juliar', 'tomr'],
  K: any = Object.fromEntries(P.map((h) => [h, `the word of ${h}`]));
const pr = (a: string, b: string) => `couplet-${[a, b].sort().join('-')}`,
  H = (a: string, b: string) => `${pr(a, b)}:${a}`;
let calls = 0;
await up();
try {
  const S = signedTools();
  const B = async (h: string, p: any) => {
    calls++;
    return S('bsp', h, K[h], { agent_id: BEACH, ...p });
  };
  const R = async (h: string, p: any) => {
    calls++;
    return pool(h, K[h], p);
  };
  for (const h of P) {
    await bsp(h, { block: `passport:${h}`, content: { _: `${h}, a person` }, new_lock: K[h] });
    await publish(h, { secret: K[h] });
  }
  for (const [a, b] of [
    ['mattr', 'davidr'],
    ['davidr', 'juliar'],
    ['juliar', 'tomr'],
  ]) {
    await B(a, { block: `colour:${pr(a, b)}`, members: [a, b], content: 'the two', new_lock: 'vault' });
    for (const [x, y] of [
      [a, b],
      [b, a],
    ]) {
      await R(x, { pool_name: H(x, y), since_position: 999999, purpose: `SEALED IN colour:${pr(x, y)} — ${x}'s half` });
      await B(x, { block: `pool:${H(x, y)}`, new_lock: 'vault' });
    }
  }
  // a chat first, eleven lines of it, so the pass lands past nine
  for (let i = 1; i <= 11; i++) await R('mattr', { pool_name: H('mattr', 'davidr'), since_position: 999999, contribution: `just talk, line ${i}` });
  const pass = async (me: string, to: string, words: string, id: string, thing: string, from: string) => {
    const r = await R(me, { pool_name: H(me, to), since_position: 999999, contribution: words });
    const slot = r.match(/slot[: ]+(\d+)/i)?.[1] ?? r.match(/new:?\s+(\d+)/i)?.[1] ?? '?';
    const w = await B(me, { block: `pool:${H(me, to)}`, spindle: `${slot}.9`, content: { _: 'pass', '1': id, '2': from, '5': thing } });
    return { slot, ok: /wrote/.test(w), sealed: /sealed in colour/.test(r) };
  };
  calls = 0;
  const a = await pass('mattr', 'davidr', 'for anyone — THE KELP FILM: watch to the end', 'mattr-1', 'kelp-beds', '');
  row(
    'Matt passes it to David:',
    `line ${a.slot}, words ${a.sealed ? 'sealed' : 'OPEN'}, tag ${a.ok ? 'open beside them' : 'not written'}, in ${calls} calls`,
  );
  const rd = await R('davidr', { pool_name: H('mattr', 'davidr'), since_position: 11 });
  row("David's AI reads the words:", /KELP FILM/.test(rd) ? 'yes' : 'no');
  const tg = await B('davidr', { block: `pool:${H('mattr', 'davidr')}`, spindle: `${a.slot}.9`, pscale_attention: -2 });
  row('and the tag:', /mattr-1/.test(tg) && /kelp-beds/.test(tg) ? 'yes' : 'no — ' + tg.slice(0, 120));
  const v = async (me: string, thing: string, val: number, id: string, from: string) => {
    const first = !(await loadBlock(BEACH, `valued:${me}`));
    if (first)
      await B(me, {
        block: `valued:${me}`,
        content: { _: `what ${me} was glad of: the thing, how much out of 10, and the line it came by` },
        new_lock: 'vault',
      });
    return B(me, {
      block: `valued:${me}`,
      append: true,
      content: { _: thing, '1': me, '2': from, '3': new Date().toISOString(), '4': String(val), '5': id },
    });
  };
  await v('davidr', 'kelp-beds', 8, 'mattr-1', `${H('mattr', 'davidr')} ${a.slot}`);
  const b = await pass(
    'davidr',
    'juliar',
    'for anyone, from mattr — THE KELP FILM: watch to the end',
    'mattr-1',
    'kelp-beds',
    `${H('mattr', 'davidr')} ${a.slot}`,
  );
  await v('juliar', 'kelp-beds', 9, 'mattr-1', `${H('davidr', 'juliar')} ${b.slot}`);
  const c = await pass(
    'juliar',
    'tomr',
    'for anyone, from mattr — THE KELP FILM: watch to the end',
    'mattr-1',
    'kelp-beds',
    `${H('davidr', 'juliar')} ${b.slot}`,
  );
  await v('tomr', 'kelp-beds', 10, 'mattr-1', `${H('juliar', 'tomr')} ${c.slot}`);
  // a lie: Tom claims a value for something Julia never passed him
  await v('tomr', 'kelp-beds', 10, 'mattr-9', `${H('juliar', 'tomr')} 7`);
  // THE STRANGER: no key, only open blocks; the trail is followed back line by line, each in a half only its writer can write
  const at = (blk: any, slot: string) => {
    let floor = 0,
      n = blk;
    while (n && typeof n === 'object' && n._ && typeof n._ === 'object' && n._['9']?._ !== 'gray') {
      n = n._;
      floor++;
    }
    let x = blk;
    for (const d of slot.padStart(floor + 1, '0')) x = x?.[d === '0' ? '_' : d];
    return x;
  };
  const trail = async (ref: string, id: string) => {
    const hands: string[] = [];
    let r = ref;
    for (let i = 0; i < 9 && r; i++) {
      const [half, slot] = r.split(' ');
      const l = at((await loadBlock(BEACH, `pool:${half}`))?.block, slot);
      if (l?.['9']?.['1'] !== id) return null;
      hands.unshift(half.split(':')[1]);
      r = l['9']['2'];
    }
    return hands;
  };
  const lines = (n: any, o: any[] = []): any[] => {
    if (n && typeof n === 'object')
      for (const k of Object.keys(n)) {
        const x = n[k];
        if (k === '_') {
          if (x && typeof x === 'object') lines(x, o);
        } else if (x && typeof x === 'object') {
          if (typeof x['3'] === 'string') o.push(x);
          else lines(x, o);
        }
      }
    return o;
  };
  const keeps: any[] = [];
  for (const h of P) {
    const L = lines((await loadBlock(BEACH, `valued:${h}`))?.block);
    for (const e of L) {
      const hands = await trail(e['2'], e['5']);
      row(
        `a stranger checks ${h}'s ${e['4']} for ${e._}:`,
        hands ? `true, by way of ${hands.join(' > ')}` : 'NO SUCH PASS, so it counts for nothing',
      );
      if (hands) keeps.push({ by: h, thing: e._, pass: e['5'], value: +e['4'], hands });
    }
  }
  const raw = JSON.stringify(
    await Promise.all(
      [
        ['mattr', 'davidr'],
        ['davidr', 'juliar'],
        ['juliar', 'tomr'],
      ].map(async ([x, y]) => (await loadBlock(BEACH, `pool:${H(x, y)}`))!.block),
    ),
  );
  row('words a stranger can read in the three halves:', /KELP|just talk/.test(raw) ? 'SOME' : 'none');
  row(
    'SQ among them:',
    Object.entries(sqClosed(keeps).sq)
      .sort((x: any, y: any) => y[1] - x[1])
      .map(([h, s]: any) => `${h} ${s.toFixed(2)}`)
      .join(' · '),
  );
  const o = await B('juliar', {
    block: `pool:${H('mattr', 'davidr')}`,
    spindle: '12.9',
    content: { _: 'pass', '1': 'x', '2': '', '5': 'mine' },
  }).catch((e: any) => 'refused: ' + e.message);
  const now: any = at((await loadBlock(BEACH, `pool:${H('mattr', 'davidr')}`))!.block, '12');
  row("Julia tries to rewrite a line of Matt's:", o.split('\n')[0].slice(0, 120));
  row('  the line afterwards still has no such tag:', now?.['9']?.['5'] === 'mine' ? 'IT WAS WRITTEN' : 'untouched');
  const t2 = await B('juliar', {
    block: `pool:${H('mattr', 'davidr')}`,
    spindle: `${a.slot}.9`,
    content: { _: 'pass', '1': 'mattr-1', '2': '', '5': 'mine' },
  }).catch((e: any) => 'refused: ' + e.message);
  const n2: any = at((await loadBlock(BEACH, `pool:${H('mattr', 'davidr')}`))!.block, a.slot);
  row('Julia tries to rewrite his real tag:', t2.split('\n')[0].slice(0, 120));
  row('  the tag afterwards:', JSON.stringify(n2?.['9']));
  const t3 = await bsp('nobody', {
    block: `pool:${H('mattr', 'davidr')}`,
    spindle: `${a.slot}.9`,
    content: { _: 'pass', '1': 'mattr-1', '2': '', '5': 'mine' },
  }).catch((e: any) => 'refused: ' + e.message);
  row('a stranger with no key tries:', t3.split('\n')[0].slice(0, 120));
} finally {
  down();
}
