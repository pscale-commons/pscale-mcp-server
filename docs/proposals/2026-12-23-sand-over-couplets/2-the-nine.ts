// SAND's own shelves: what happens at the tenth receipt on one topic, and at the tenth gift. Pure functions of src/sand.ts, no beach.
import {
  findReceiptSlot,
  collectReceipts,
  receiptsFromSender,
  evaluationContent,
  evalSlotAddress,
  topicNodeAddress,
  nextGaveSlot,
  collectGaves,
  gaveContent,
  gaveSlotAddress,
  computeBalance,
} from '../src/sand.js';
import { writeAt, readAt } from '../src/bsp.js';
const row = (a: string, b: any) => console.log('  ' + a.padEnd(70) + b);
const p: any = { _: 'passport' };
const slots: string[] = [];
for (let i = 1; i <= 14; i++) {
  const node: any = readAt(p, topicNodeAddress('0.34'));
  const { slot } = findReceiptSlot(node && typeof node === 'object' ? node : null, `giver${i}`, `id-${i}`);
  slots.push(slot);
  writeAt(
    p,
    evalSlotAddress('0.34', slot),
    evaluationContent({ verdict: 'pass', v_latest: 1, giver_total: 1, ts: '2026-12-23T00:00:00Z', probe_id: `id-${i}`, sender: `giver${i}` }),
  );
}
row('fourteen receipts written on one topic, at places:', slots.join(' '));
row('receipts the balance counts:', collectReceipts(p).length + ' of 14');
row(
  'receipts found one sender at a time:',
  Array.from({ length: 14 }, (_, i) => receiptsFromSender(readAt(p, topicNodeAddress('0.34')) as any, `giver${i + 1}`).length).reduce(
    (a, b) => a + b,
    0,
  ) + ' of 14',
);
row('balance those fourteen should give (14):', (await computeBalance('me', p, async () => null)).balance);
const g: any = { _: 'passport' };
const gs: string[] = [];
for (let i = 1; i <= 14; i++) {
  const s = nextGaveSlot(g);
  gs.push(s);
  writeAt(g, gaveSlotAddress(s), gaveContent({ voicing: 'x', probe_id: `g-${i}`, n: 1, to: `r${i}`, topic: '0.34', ts: '2026-12-23T00:00:00Z' }));
}
row('fourteen gifts written, at places:', gs.join(' '));
row('gifts found again:', collectGaves(g).length + ' of 14');
