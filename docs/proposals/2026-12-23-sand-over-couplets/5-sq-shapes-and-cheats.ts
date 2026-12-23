// How the SQ behaves with values and no credits. Invented people; a fixed seed, so it can be run again.
import { sqClosed, sqFrom, given, type Keep } from './sq.js';
let seed = 20261223;
const rnd = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const norm = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.283185 * rnd());
const clip = (x: number) => Math.max(1, Math.min(10, Math.round(x)));
const row = (a: string, b: any) => console.log('  ' + a.padEnd(74) + b);
const rank = (o: any, ks: string[]) => {
  const s = [...ks].sort((a, b) => (o[b] ?? 0) - (o[a] ?? 0));
  return Object.fromEntries(s.map((k, i) => [k, i]));
};
const spear = (a: any, b: any, ks: string[]) => {
  const x = rank(a, ks),
    y = rank(b, ks),
    n = ks.length;
  return 1 - (6 * ks.reduce((t, k) => t + (x[k] - y[k]) ** 2, 0)) / (n * (n * n - 1));
};
const K = (by: string, to: string, value: number, i = 0): Keep => ({ by, thing: 't', pass: `${by}-${to}-${i}`, value, hands: [to] });
console.log('1 · THE SHAPES THE BOOK NEVER MET (it assumed a team who all value each other)');
const team: Keep[] = [];
for (const a of 'abcdef') for (const b of 'abcdef') if (a !== b) team.push(K(a, b, 1 + Math.floor(rnd() * 10)));
const star: Keep[] = [];
for (let i = 0; i < 8; i++) {
  star.push(K(`l${i}`, 'hub', 9), K('hub', `l${i}`, 5));
}
const sparse: Keep[] = [K('ana', 'ben', 8), K('ben', 'cai', 9), K('dee', 'cai', 6), K('eli', 'ben', 7)];
for (const [n, k] of [
  ['a team of six who all value each other', team],
  ['one helper and eight people helped', star],
  ['four thank-yous among five people', sparse],
] as [string, Keep[]][]) {
  const r = sqClosed(k, { raw: true }),
    m = sqClosed(k);
  const sum = Object.values(r.sq).reduce((a, b) => a + b, 0);
  const same = n.startsWith('a team') ? ` · same answer: ${Object.keys(r.sq).every((p) => Math.abs(r.sq[p] - m.sq[p]) < 0.02)}` : '';
  row(
    n + ", the book's passes exactly:",
    r.settled ? `settles in ${r.passes}` : `does not settle in fifty${sum < 0.5 ? ' (everything drains away)' : ' (swings for ever)'}`,
  );
  row('   with the two small additions:', (m.settled ? `settles in ${m.passes}` : 'does not settle') + same);
}
console.log('2 · DOES IT FIND WHO IS REALLY HELPFUL? sixty people, each knowing about six, 40 runs');
const runs = 40;
const acc: any = { sq: 0, from: 0, avg: 0, sum: 0, credit: 0 };
const infl: any = { sq: 0, from: 0, avg: 0, sum: 0 };
for (let t = 0; t < runs; t++) {
  const P = Array.from({ length: 60 }, (_, i) => `p${i}`),
    good: any = Object.fromEntries(P.map((p) => [p, Math.max(0, 5.5 + 2.2 * norm())])),
    scale: any = Object.fromEntries(P.map((p) => [p, 0.6 + 0.9 * rnd()]));
  const mk = (flat: Set<string>) => {
    const ks: Keep[] = [];
    for (const a of P) {
      const f = new Set<string>();
      while (f.size < 6) {
        const b = P[Math.floor(rnd() * 60)];
        if (b !== a) f.add(b);
      }
      for (const b of f) {
        const n = 1 + Math.floor(rnd() * 3);
        for (let i = 0; i < n; i++) if (rnd() < 0.25 + good[b] / 14) ks.push(K(a, b, flat.has(a) ? 10 : clip(scale[a] * good[b] + 1.2 * norm()), i));
      }
    }
    return ks;
  };
  const score = (ks: Keep[], o: any) => {
    const { V } = given(ks);
    const s: any = {},
      c: any = {};
    for (const [, r] of V)
      for (const [q, v] of r) {
        s[q] = (s[q] ?? 0) + v;
      }
    for (const k of ks) c[k.hands[0]] = (c[k.hands[0]] ?? 0) + 1;
    const avg = Object.fromEntries(Object.keys(s).map((q) => [q, s[q] / c[q]]));
    const sq = sqClosed(ks).sq;
    o.sq += spear(good, sq, P);
    o.avg += spear(good, avg, P);
    o.sum += spear(good, s, P);
    let f = 0;
    for (const me of P.slice(0, 12)) {
      const v = sqFrom(me, ks),
        seen = Object.keys(v);
      f += seen.length > 3 ? spear(good, v, seen) : 0;
    }
    o.from += f / 12;
  };
  score(mk(new Set()), acc);
  score(mk(new Set(P.slice(0, 20))), infl);
}
row('agreement with true helpfulness (1 is perfect, 0 is chance): SQ', (acc.sq / runs).toFixed(2));
row('   adding up the values:', (acc.sum / runs).toFixed(2));
row('   the average value, as stars are averaged:', (acc.avg / runs).toFixed(2));
row("   SQ from one person's own view, over the 20 or so they can see:", (acc.from / runs).toFixed(2));
row(
  'a third of them give everyone 10: SQ / adding / average',
  `${(infl.sq / runs).toFixed(2)} / ${(infl.sum / runs).toFixed(2)} / ${(infl.avg / runs).toFixed(2)}`,
);
console.log('3 · THE CHEATS: fifty honest people, and one cheat with forty made-up accounts praising them, 20 runs');
const c: any = { sum: 0, avg: 0, sq: 0, sqi: 0, from: 0, fromi: 0 };
const R = 20;
for (let t = 0; t < R; t++) {
  const P = Array.from({ length: 50 }, (_, i) => `p${i}`),
    good: any = Object.fromEntries(P.map((p) => [p, Math.max(0, 5.5 + 2.2 * norm())]));
  const ks: Keep[] = [];
  for (const a of P)
    for (let j = 0; j < 6; j++) {
      const b = P[Math.floor(rnd() * 50)];
      if (b !== a) ks.push(K(a, b, clip(good[b] + norm()), j));
    }
  const fake = Array.from({ length: 40 }, (_, i) => `x${i}`);
  for (const f of fake) {
    ks.push(K(f, 'cheat', 10));
    ks.push(K('cheat', f, 10));
  }
  const pos = (o: any) => 1 + Object.values(o).filter((v: any) => v > (o['cheat'] ?? 0)).length;
  const { V } = given(ks);
  const s: any = {},
    n: any = {};
  for (const [, r] of V) for (const [q, v] of r) s[q] = (s[q] ?? 0) + v;
  for (const k of ks) n[k.hands[0]] = (n[k.hands[0]] ?? 0) + 1;
  const avg = Object.fromEntries(Object.keys(s).map((q) => [q, s[q] / n[q]]));
  c.sum += pos(s);
  c.avg += pos(avg);
  c.sq += pos(sqClosed(ks).sq);
  let f = 0;
  for (const me of P) f += sqFrom(me, ks)['cheat'] ?? 0;
  c.from += f / 50;
  const k2 = [...ks, K(P[0], 'cheat', 10)];
  let g = 0;
  for (const me of P) g += sqFrom(me, k2)['cheat'] ?? 0;
  c.fromi += g / 50;
}
row('where the cheat comes, of 51 real names: adding up', (c.sum / R).toFixed(0) + ' (first)');
row('   the average', (c.avg / R).toFixed(0));
row("   the book's SQ over everyone at once", (c.sq / R).toFixed(0));
row("   SQ from each person's own view: the cheat's mean share", (c.from / R).toFixed(3));
row('   and if one honest person is fooled:', (c.fromi / R).toFixed(3));
