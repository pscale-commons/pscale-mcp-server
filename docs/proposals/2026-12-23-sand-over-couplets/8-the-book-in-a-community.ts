// THE BOOK'S SQ, UNCHANGED, IN A TOPIC'S COMMUNITY OF VOUCHED PEOPLE: passes travel along couplets, each keeper's value is shared along the hands.
import { given, sqClosed, type Keep } from './sq.js';
let seed = 99;
const rnd = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const pick = (a: any[]) => a[Math.floor(rnd() * a.length)];
const row = (a: string, b: any) => console.log('  ' + a.padEnd(70) + b);
// the original and nothing else, among those who have both given and been given to (the ratio received over given exists only for them); the rest stand at 1
export function original(keeps: Keep[], commons = 0) {
  const { V, people } = given(keeps);
  let P = people;
  for (;;) {
    const S = new Set(P);
    const g = new Set(P.filter((p) => [...(V.get(p) ?? new Map()).keys()].some((q) => S.has(q)))),
      r = new Set(P.flatMap((p) => [...(V.get(p) ?? new Map()).keys()].filter((q) => S.has(q))));
    const n = P.filter((p) => g.has(p) && r.has(p));
    if (n.length === P.length) break;
    P = n;
  }
  const n = P.length,
    ix = new Map(P.map((p, i) => [p, i]));
  if (!n) return { sq: Object.fromEntries(people.map((p) => [p, 1])), n, settled: true, passes: 0, low: 0 };
  let FV = P.map((p) => {
    const row = P.map((q) => (V.get(p)?.get(q) ?? 0) + (q !== p && n > 1 ? commons / (n - 1) : 0));
    const t = row.reduce((a, b) => a + b, 0);
    return row.map((x) => x / t);
  });
  let settled = false,
    passes = 0;
  let G = P.map(() => 1);
  for (; passes < 50; passes++) {
    const R = P.map((_, j) => FV.reduce((t, r) => t + r[j], 0));
    G = FV.map((r) => r.reduce((a, b) => a + b, 0));
    const ratio = R.map((x, i) => (G[i] > 1e-9 ? x / G[i] : 1));
    if (ratio.every((x) => x >= 0.995 && x <= 1.005)) {
      settled = true;
      break;
    }
    FV = FV.map((r, i) => r.map((x) => x * ratio[i]));
  }
  return { sq: Object.fromEntries(people.map((p) => [p, ix.has(p) ? G[ix.get(p)!] : 1])), n, settled, passes, low: G.filter((x) => x < 0.01).length };
}
function community(N: number, passes: number) {
  const E: number[][] = Array.from({ length: N }, () => []);
  for (let i = 1; i < N; i++) {
    const j = Math.floor(rnd() * i);
    E[i].push(j);
    E[j].push(i);
  }
  for (let k = 0; k < N / 2; k++) {
    const a = Math.floor(rnd() * N),
      b = Math.floor(rnd() * N);
    if (a !== b && !E[a].includes(b)) {
      E[a].push(b);
      E[b].push(a);
    }
  }
  const gen = Array.from({ length: N }, () => 1 + 2.2 * rnd()),
    ks: Keep[] = [];
  for (let p = 0; p < passes; p++) {
    let at = Math.floor(rnd() * N),
      worth = 1 + 9 * rnd();
    const hands = [at],
      seen = new Set([at]);
    for (let h = 0; h < 5; h++) {
      const to = E[at].filter((x) => !seen.has(x));
      if (!to.length) break;
      const b = pick(to);
      seen.add(b);
      ks.push({
        by: `p${b}`,
        thing: 't',
        pass: `x${p}`,
        value: Math.max(1, Math.min(10, Math.round((gen[b] * worth) / 2))),
        hands: hands.map((x) => `p${x}`),
      });
      if (rnd() > worth / 11) break;
      hands.push(b);
      at = b;
    }
  }
  return ks;
}
console.log("HOW OFTEN THE BOOK'S OWN PASSES SETTLE, 200 invented communities each: original / with one extra mark from each person to everyone");
for (const [N, p] of [
  [6, 10],
  [6, 30],
  [12, 20],
  [12, 60],
  [25, 50],
  [25, 150],
  [60, 300],
]) {
  let a = 0,
    b = 0,
    z = 0,
    core = 0,
    mx = 0;
  for (let t = 0; t < 200; t++) {
    const ks = community(N, p);
    const o = original(ks),
      c = original(ks, 1);
    if (o.settled) a++;
    if (c.settled) b++;
    if (o.low) z++;
    core += o.n;
    mx = Math.max(mx, c.passes);
  }
  row(
    `${N} people, ${p} passes`,
    `${(a / 2).toFixed(0)}% / ${(b / 2).toFixed(0)}%  · weighed on average: ${(core / 200).toFixed(1)} of ${N} · someone driven to nothing: ${(z / 2).toFixed(0)}%`,
  );
}
console.log('ONE COUNTED PERSON BRINGS IN FORTY FAKES WHO PRAISE THEM (25 real people, 150 passes)');
{
  let first = 0,
    cut = 0;
  for (let t = 0; t < 100; t++) {
    const ks = community(25, 150);
    const f: Keep[] = [];
    for (let i = 0; i < 40; i++)
      f.push(
        { by: `x${i}`, thing: 't', pass: `f${i}`, value: 10, hands: ['p3'] },
        { by: 'p3', thing: 't', pass: `g${i}`, value: 10, hands: [`x${i}`] },
      );
    const all = original([...ks, ...f], 1).sq;
    const rank = 1 + Object.values(all).filter((x) => x > all.p3).length;
    if (rank === 1) first++;
    const real = ks
      .filter((k) => k.by !== 'p3')
      .map((k) => ({ ...k, hands: k.hands.filter((h) => h !== 'p3') }))
      .filter((k) => k.hands.length);
    const after = original(real, 1).sq;
    if (!Object.keys(after).some((h) => h[0] === 'x' || h === 'p3')) cut++;
  }
  row('they come first while they are counted', `${first} of 100`);
  row('gone, all forty-one, once the one who vouched takes it back', `${cut} of 100`);
}
