// FEASIBILITY: SAND with values in place of credits, over sealed couplets, built only from functions the router already has.
import { up, down, bsp, publish, signedTools, pool, BEACH } from './rig-pool.js';
import { sealer, readSeal, wearFor } from '../src/colour.js';
import { appendToBeach, loadBlock, getPublicKeys } from '../src/db.js';
import { signHop, verifyChainSigned } from '../src/sand.js';
import { deriveKeypair } from '../src/keys.js';
import { sqClosed, sqFrom, thingValues } from './sq.js';
const row = (a: string, b: any) => console.log('  ' + a.padEnd(64) + b);
const P = ['mattr', 'davidr', 'juliar', 'tomr', 'annar'],
  K: any = Object.fromEntries(P.map((h) => [h, `the word of ${h}`]));
const pr = (a: string, b: string) => `couplet-${[a, b].sort().join('-')}`,
  halfOf = (a: string, b: string) => `pool:${pr(a, b)}:${a}`;
const seed: any = {};
const sign = async (h: string, id: string, prev: string) => signHop(id, prev, (seed[h] ??= await deriveKeypair(K[h], h)).ed25519.secretKey);
const lines = (n: any, out: any[] = []): any[] => {
  if (n && typeof n === 'object')
    for (const k of Object.keys(n).sort()) {
      if (k === '_') {
        if (n._ && typeof n._ === 'object' && n._['9']?._ !== 'gray') lines(n._, out);
      } else if (/^[1-9]$/.test(k)) {
        const v = n[k];
        if (v && typeof v === 'object' && typeof v['3'] === 'string') out.push(v);
        else lines(v, out);
      }
    }
  return out;
};
/** say a pass in my half: the words sealed in the pair's colour, the tag open beside them */
async function passOn(me: string, to: string, words: string, tag: any) {
  const hop = Object.keys(tag['4'] ?? {}).filter((k) => /^[1-9]$/.test(k)).length,
    prev = hop ? tag['4'][String(hop)]['2'] : '';
  const chain = { _: 'hands', ...(tag['4'] ?? {}), [String(hop + 1)]: { '1': me, '2': await sign(me, tag['1'], prev) } };
  const seal = await sealer(BEACH, `colour:${pr(me, to)}`, K[me], me);
  const e: any = {
    _: seal(words).envelope,
    '1': me,
    '2': '',
    '3': new Date().toISOString(),
    '9': { ...tag, '4': Object.fromEntries(Object.entries(chain).sort()) },
  };
  return appendToBeach(BEACH, halfOf(me, to), e, K[me]);
}
/** what stands for me in the other's half: words opened with my key, the tag's hands checked against their published keys */
async function meet(me: string, from: string) {
  const b: any = (await loadBlock(BEACH, halfOf(from, me)))!.block;
  const L = lines(b);
  await wearFor(
    L.map((x) => x._),
    BEACH,
    K[me],
    me,
  );
  return Promise.all(
    L.map(async (e) => {
      const t = e['9'];
      const chain = t
        ? Object.keys(t['4'])
            .filter((k) => /^[1-9]$/.test(k))
            .map((k) => ({ agent: t['4'][k]['1'], sig: t['4'][k]['2'] }))
        : [];
      const v = t ? await verifyChainSigned(t['1'], chain, async (h) => (await getPublicKeys(h))?.ed25519 ?? null) : null;
      return {
        words: readSeal(e._, BEACH)?.text ?? (typeof e._ === 'string' ? e._ : '?'),
        tag: t,
        hands: chain.map((c) => c.agent),
        checked: v?.valid === true,
      };
    }),
  );
}
/** keep it: one open line of my own, what it was worth to me and whose hands it came through; never the words */
const keep = (me: string, m: any, value: number) =>
  appendToBeach(
    BEACH,
    `valued:${me}`,
    { _: m.tag['5'], '1': me, '2': m.tag['1'], '3': new Date().toISOString(), '4': String(value), '5': m.hands.join(' ') } as any,
    K[me],
  );
await up();
try {
  for (const h of P) {
    await bsp(h, { block: `passport:${h}`, content: { _: `${h}, a person` }, new_lock: K[h] });
    await publish(h, { secret: K[h] });
    await bsp(h, { block: `valued:${h}`, content: { _: `what ${h} was glad of` }, new_lock: K[h] });
  }
  const S = signedTools();
  const made = async (a: string, b: string) => {
    await S('bsp', a, K[a], { agent_id: BEACH, block: `colour:${pr(a, b)}`, members: [a, b], content: 'the two', new_lock: 'vault' });
    for (const [x, y] of [
      [a, b],
      [b, a],
    ]) {
      await pool(x, K[x], { pool_name: `${pr(x, y)}:${x}`, since_position: 999999, purpose: `SEALED IN colour:${pr(x, y)} — ${x}'s half` });
      await S('bsp', x, K[x], { agent_id: BEACH, block: halfOf(x, y), new_lock: 'vault' });
    }
  };
  await Promise.all([made('mattr', 'davidr'), made('davidr', 'juliar'), made('juliar', 'tomr'), made('davidr', 'annar')]);
  const W = 'THE KELP FILM: watch it to the end, it changes at minute forty';
  await passOn('mattr', 'davidr', W, { _: 'rider', '1': 'm-1', '5': 'kelp-beds' });
  let m = (await meet('davidr', 'mattr'))[0];
  row('David meets it:', `"${m.words.slice(0, 30)}…" · hands ${m.hands.join(' > ')} · signatures ${m.checked ? 'good' : 'BAD'}`);
  await keep('davidr', m, 8);
  await passOn('davidr', 'juliar', m.words, m.tag);
  m = (await meet('juliar', 'davidr'))[0];
  row('Julia meets it:', `"${m.words.slice(0, 30)}…" · hands ${m.hands.join(' > ')} · signatures ${m.checked ? 'good' : 'BAD'}`);
  await keep('juliar', m, 9);
  await passOn('juliar', 'tomr', m.words, m.tag);
  m = (await meet('tomr', 'juliar'))[0];
  row('Tom meets it:', `"${m.words.slice(0, 30)}…" · hands ${m.hands.join(' > ')} · signatures ${m.checked ? 'good' : 'BAD'}`);
  await keep('tomr', m, 10);
  // twelve more passes from Matt to David, so nothing hides a nine limit
  for (let i = 2; i <= 13; i++) await passOn('mattr', 'davidr', `${i} another find`, { _: 'rider', '1': `m-${i}`, '5': 'kelp-beds' });
  const all = await meet('davidr', 'mattr');
  row("lines in Matt's half, all opened by David:", `${all.filter((x) => x.words !== '?').length} of 13`);
  for (const x of all.slice(1)) await keep('davidr', x, 5);
  // a pass of David's own to Anna, and one she only half likes
  await passOn('davidr', 'annar', 'a tide table for the kelp beds', { _: 'rider', '1': 'd-1', '5': 'kelp-beds' });
  const an = (await meet('annar', 'davidr'))[0];
  await keep('annar', an, 3);
  // A FORGED HAND
  await passOn('davidr', 'annar', 'a forged one', {
    _: 'rider',
    '1': 'd-2',
    '5': 'kelp-beds',
    '4': { '1': { '1': 'juliar', '2': await sign('davidr', 'd-2', '') } },
  });
  const fg = (await meet('annar', 'davidr'))[1];
  row("a line claiming Julia's hand that she never signed:", fg.checked ? 'ACCEPTED' : 'caught');
  // THE STRANGER, with no key at all
  const vals: any[] = [];
  for (const h of P)
    for (const e of lines((await loadBlock(BEACH, `valued:${h}`))!.block))
      vals.push({ by: h, thing: e._, pass: e['2'], value: Number(e['4']), hands: e['5'].split(' ') });
  const seen: any = (await loadBlock(BEACH, halfOf('mattr', 'davidr')))!.block;
  const leak = JSON.stringify(seen).includes('KELP FILM');
  row(
    "a stranger reads Matt's half:",
    leak ? 'THE WORDS' : 'no words; the tag only: ' + JSON.stringify({ thing: lines(seen)[0]['9']['5'], id: lines(seen)[0]['9']['1'] }),
  );
  row('values a stranger counts, all of them:', vals.length + ' (David alone kept 13)');
  row('the kelp-beds community, from open facts only:', [...new Set(vals.flatMap((v) => [v.by, ...v.hands]))].join(', '));
  row(
    'a stranger opens any of the 17 sealed lines:',
    JSON.stringify(
      await Promise.all(
        [
          ['mattr', 'davidr'],
          ['davidr', 'juliar'],
          ['juliar', 'tomr'],
          ['davidr', 'annar'],
        ].map(async ([a, b]) => lines((await loadBlock(BEACH, halfOf(a, b)))!.block).filter((e) => typeof e._ === 'string').length),
      ),
    ),
  );
  const show = (o: any) =>
    Object.entries(o)
      .sort((a: any, b: any) => b[1] - a[1])
      .map(([h, v]: any) => `${h} ${v.toFixed(2)}`)
      .join(' · ');
  const c = sqClosed(vals);
  row("SQ among them, the book's way:", show(c.sq) + `  (settled in ${c.passes} passes)`);
  row('SQ as Anna sees it, from her own thanks outward:', show(sqFrom('annar', vals)));
  row("what the thing is worth, the keepers' median:", JSON.stringify(thingValues(vals)));
} finally {
  down();
}
