// WHAT HAPPENS TODAY: SAND over a grain and over a couplet, with the words private. The router's own code, nothing changed.
import { up, down, bsp, publish, signedTools, pool, reach, BEACH } from './rig-pool.js';
import { installSignedIn } from '../src/signin.js';
import { handleNetworking, networkingParamsSchema } from '../src/tools/networking.js';
import { handleGrainReach, grainReachParamsSchema } from '../src/tools/grain.js';
import { loadBlock } from '../src/db.js';
import { pairId } from '../src/locks.js';
const D = 'davidr',
  M = 'mattr',
  J = 'juliar',
  K: any = { davidr: 'word of david', mattr: 'word of matt', juliar: 'word of julia' };
const row = (a: string, b: string) => console.log('  ' + a.padEnd(66) + b);
const reg: any = {};
const stub: any = {
  tool: (...x: any[]) => {
    reg[x[0]] = x[x.length - 1];
  },
};
installSignedIn(stub);
stub.tool('net', '', networkingParamsSchema, {}, handleNetworking);
stub.tool('reach', '', grainReachParamsSchema, {}, handleGrainReach);
const call = async (t: string, h: string, p: any, s = `c-${h}-${Math.random()}`) =>
  (await reg[t](p, { sessionId: s, authInfo: { token: 't', clientId: 'c', scopes: ['bsp'], extra: { signedIn: { handle: h, key: K[h] } } } })).content
    .map((x: any) => x.text)
    .join('\n');
await up();
try {
  for (const h of [D, M, J]) {
    await bsp(h, { block: `passport:${h}`, content: { _: `${h}, a person` }, new_lock: K[h] });
    await publish(h, { secret: K[h] });
  }
  const S = signedTools();
  const pr = (a: string, b: string) => `couplet-${[a, b].sort().join('-')}`;
  console.log('A GRAIN');
  const pid = pairId(D, M),
    g = `grain:${pid}`;
  await reach(D, { partner_handle: M, description: 'the two', my_side_content: 'hello', my_passphrase: K[D] });
  await reach(M, { partner_handle: D, description: 'the two', my_side_content: 'hello', my_passphrase: K[M] });
  const side = [D, M].sort().indexOf(M) + 1;
  const tag = (id: string, topic = '34') => ({ _: 'rider', '1': id, '5': topic });
  let r = await S('bsp', M, K[M], {
    agent_id: `grain:${pid}`,
    spindle: String(side),
    append: true,
    content: { _: 'THE KELP FILM IS WORTH AN HOUR', 1: M, 3: new Date().toISOString(), 9: tag('m-1') },
    enc_secret: 'vault',
  }).catch((e: any) => String(e.message));
  row('a pass sealed on a grain, as grains are sealed today:', /gray|encrypted|append/.test(r) ? r.split('\n')[0].slice(0, 80) : r.slice(0, 80));
  r = await call('net', D, { agent_id: D, channel: g });
  row('does SAND see it?', /verified 1/.test(r) ? 'yes' : 'NO — "' + (r.match(/\(no new probes[^)]*\)/)?.[0] ?? r.slice(0, 80)) + '"');
  await S('bsp', M, K[M], {
    agent_id: `grain:${pid}`,
    spindle: String(side),
    append: true,
    gray: false,
    content: { _: 'THE KELP FILM IS WORTH AN HOUR', 1: M, 3: new Date().toISOString(), 9: tag('m-2') },
  });
  r = await call('net', D, { agent_id: D, channel: g });
  row('the same pass left open:', /verified 1/.test(r) ? 'SAND sees it, and so does everyone: the words stand in the open' : 'not seen');
  console.log('A COUPLET');
  const p = pr(D, M),
    c = `colour:${p}`;
  await S('bsp', D, K[D], { agent_id: BEACH, block: c, members: [D, M], content: 'the two', new_lock: 'vault' });
  const half = async (a: string, b: string) => {
    const q = pr(a, b);
    await pool(a, K[a], { pool_name: `${q}:${a}`, since_position: 999999, purpose: `SEALED IN colour:${q} — ${a}'s half` });
    await S('bsp', a, K[a], { agent_id: BEACH, block: `pool:${q}:${a}`, new_lock: 'vault' });
  };
  await half(D, M);
  await half(M, D);
  r = await pool(M, K[M], { pool_name: `${p}:${M}`, since_position: 999999, contribution: 'THE KELP FILM IS WORTH AN HOUR' });
  row('the words said in his half:', /sealed in colour/.test(r) ? 'sealed' : 'OPEN');
  r = await S('bsp', M, K[M], { agent_id: BEACH, block: `pool:${p}:${M}`, spindle: '1.9', content: tag('m-3') });
  row('the tag written open beside them, by hand:', r.split('\n')[0].slice(0, 70));
  const raw: any = (await loadBlock(BEACH, `pool:${p}:${M}`))!.block;
  row('what a stranger sees of that line:', `words ${typeof raw['1']._ === 'object' ? 'sealed' : 'OPEN'} · tag ${JSON.stringify(raw['1']['9'])}`);
  r = await call('net', D, { agent_id: D, channel: `pool:${p}:${M}` });
  row('does SAND see it?', /verified 1/.test(r) ? 'YES, with nothing changed in the code' : 'no');
  console.log(
    r
      .split('\n')
      .slice(4, 12)
      .map((x) => '      ' + x)
      .join('\n'),
  );
  r = await call('net', D, { agent_id: D, channel: `pool:${p}:${M}`, execute: [{ slot: '1', verb: 'keep', credit_accept: 0 }] });
  row('David keeps it:', (r.match(/\[(ok|FAIL)\] keep[^\n]*/)?.[0] ?? '?').slice(0, 110));
  const dp: any = (await loadBlock(D, 'passport'))!.block;
  row("on David's passport, for anyone to read:", JSON.stringify(dp['6']).slice(0, 190));
  await S('bsp', D, K[D], { agent_id: BEACH, block: `colour:${pr(D, J)}`, members: [D, J], content: 'the two', new_lock: 'vault' });
  await half(D, J);
  r = await call('net', D, {
    agent_id: D,
    channel: `pool:${p}:${M}`,
    execute: [{ slot: '1', verb: 'forward', to_channel: `pool:${pr(D, J)}:${D}`, transform: 'THE KELP FILM IS WORTH AN HOUR' }],
    enc_secret: 'vault',
  });
  row("David passes it on to Julia's couplet:", (r.match(/\[(ok|FAIL)\] forward[^\n]*/)?.[0] ?? '?').slice(0, 120));
  const fw: any = (await loadBlock(BEACH, `pool:${pr(D, J)}:${D}`))!.block;
  row('…and the words there are:', typeof fw['1']?._ === 'object' ? 'sealed' : 'IN THE OPEN: ' + String(fw['1']?._).slice(0, 40));
  row(
    '…its signed chain:',
    JSON.stringify(
      Object.values(fw['1']?.['9']?.['4'] ?? {})
        .filter((x: any) => x?.['1'])
        .map((x: any) => x['1']),
    ),
  );
} finally {
  down();
}
