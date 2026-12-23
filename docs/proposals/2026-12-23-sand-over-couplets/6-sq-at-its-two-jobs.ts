import { sqClosed, sqFrom, given, type Keep } from './sq.js';
let seed = 7;
const rnd = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};
const norm = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.283185 * rnd());
const clip = (x: number) => Math.max(1, Math.min(10, Math.round(x)));
const row = (a: string, b: any) => console.log('  ' + a.padEnd(78) + b);
const K = (by: string, to: string, value: number, i = 0): Keep => ({ by, thing: 't', pass: `${by}-${to}-${i}`, value, hands: [to] });
const spear = (a: any, b: any, ks: string[]) => {
  const rk = (o: any) => {
    const s = [...ks].sort((x, y) => (o[y] ?? 0) - (o[x] ?? 0));
    return Object.fromEntries(s.map((k, i) => [k, i]));
  };
  const x = rk(a),
    y = rk(b),
    n = ks.length;
  return 1 - (6 * ks.reduce((t, k) => t + (x[k] - y[k]) ** 2, 0)) / (n * (n * n - 1));
};
const pears = (a: number[], b: number[]) => {
  const m = (z: number[]) => z.reduce((x, y) => x + y, 0) / z.length,
    ma = m(a),
    mb = m(b);
  return (
    a.reduce((t, x, i) => t + (x - ma) * (b[i] - mb), 0) /
    Math.sqrt(a.reduce((t, x) => t + (x - ma) ** 2, 0) * b.reduce((t, x) => t + (x - mb) ** 2, 0))
  );
};
// one pass: everyone's thanks as shares, everyone's say equal
const once = (ks: Keep[]) => {
  const { V } = given(ks);
  const o: any = {};
  for (const [, r] of V) {
    const t = [...r.values()].reduce((a, b) => a + b, 0);
    for (const [q, v] of r) o[q] = (o[q] ?? 0) + v / t;
  }
  return o;
};
// read first: the average value a person's passes had among those I trust, each heard by how much I thanked them, me first
const readFirst = (me: string, ks: Keep[]) => {
  const mean: any = {};
  for (const k of ks) {
    const m = (mean[k.by] ??= {});
    const c = (m[k.hands[0]] ??= [0, 0]);
    c[0] += k.value;
    c[1]++;
  }
  const { V } = given(ks);
  const r = V.get(me);
  if (!r) return {};
  const tot = [...r.values()].reduce((a, b) => a + b, 0);
  const w: any = { [me]: 1 };
  for (const [q, v] of r) w[q] = (v / tot) * r.size;
  const N: any = {},
    D: any = {};
  for (const [i, wi] of Object.entries(w) as any)
    for (const [x, [s, n]] of Object.entries(mean[i] ?? {}) as any) {
      if (x === me) continue;
      N[x] = (N[x] ?? 0) + wi * s;
      D[x] = (D[x] ?? 0) + wi * n;
    }
  return Object.fromEntries(Object.keys(N).map((x) => [x, N[x] / D[x]]));
};
console.log("A · SHARING MONEY AMONG A TEAM (what the makers' column needs): eight people who value each other, 300 runs");
{
  let a: any = { sq: 0, once: 0, sum: 0, eq: 0 },
    st = 0,
    big = 0;
  const R = 300;
  for (let t = 0; t < R; t++) {
    const P = [...'abcdefgh'],
      w: any = Object.fromEntries(P.map((p) => [p, Math.exp(0.5 * norm())])),
      gen: any = Object.fromEntries(P.map((p) => [p, 0.4 + 1.2 * rnd()]));
    const tot = P.reduce((x, p) => x + w[p], 0);
    const ks = P.flatMap((x) =>
      P.filter((y) => y !== x).map((y) => K(x, y, Math.max(1, Math.min(10, Math.round(gen[x] * 4.5 * w[y] * (1 + 0.15 * norm())))))),
    );
    const r = sqClosed(ks, { raw: true });
    if (r.settled) st++;
    big = Math.max(big, r.passes);
    const sh = (o: any) => {
        const s = P.reduce((x, p) => x + (o[p] ?? 0), 0);
        return P.map((p) => (o[p] ?? 0) / s);
      },
      truth = P.map((p) => w[p] / tot);
    const err = (o: any) => sh(o).reduce((x, v, i) => x + Math.abs(v - truth[i]), 0) / 2;
    const { V } = given(ks);
    const s: any = {};
    for (const [, m] of V) for (const [q, v] of m) s[q] = (s[q] ?? 0) + v;
    a.sq += err(r.sq);
    a.once += err(once(ks));
    a.sum += err(s);
    a.eq += err(Object.fromEntries(P.map((p) => [p, 1])));
  }
  row(`the book's passes settle in ${st} of ${R}, the slowest taking`, big + ' passes');
  row('money put in the wrong hands, on average: by SQ', ((100 * a.sq) / R).toFixed(1) + '%');
  row('   by adding up values', ((100 * a.sum) / R).toFixed(1) + '%');
  row('   shared equally', ((100 * a.eq) / R).toFixed(1) + '%');
}
console.log('B · THE SAME TEAM WITH ONE MEMBER GAMING IT: gives their friend 10 and everyone else 1');
{
  let a: any = { sq: 0, sum: 0 };
  const R = 300;
  for (let t = 0; t < R; t++) {
    const P = [...'abcdefgh'],
      w: any = Object.fromEntries(P.map((p) => [p, Math.exp(0.5 * norm())]));
    const base = (g: boolean) =>
      P.flatMap((x) =>
        P.filter((y) => y !== x).map((y) => K(x, y, g && (x === 'a' || x === 'b') ? (y === 'a' || y === 'b' ? 10 : 1) : clip(4.5 * w[y]))),
      );
    const share = (o: any) => (o['a'] + o['b']) / P.reduce((x, p) => x + (o[p] ?? 0), 0);
    const sum = (ks: Keep[]) => {
      const { V } = given(ks);
      const s: any = {};
      for (const [, m] of V) for (const [q, v] of m) s[q] = (s[q] ?? 0) + v;
      return s;
    };
    a.sq += share(sqClosed(base(true)).sq) - share(sqClosed(base(false)).sq);
    a.sum += share(sum(base(true))) - share(sum(base(false)));
  }
  row('what two people gain by praising only each other: under SQ', '+' + ((100 * a.sq) / R).toFixed(1) + ' points of the pot');
  row('   under adding up', '+' + ((100 * a.sum) / R).toFixed(1) + ' points');
}
console.log('C · WHOSE PASS TO READ FIRST, across an open network: sixty people, 40 runs');
{
  const z = () => ({ sq: 0, view: 0, read: 0, avg: 0 });
  const run = (flat: number, ring: boolean) => {
    const o: any = z();
    let cheatRead = 0,
      seenCheat = 0;
    const R = 40;
    for (let t = 0; t < R; t++) {
      const P = Array.from({ length: 60 }, (_, i) => `p${i}`),
        good: any = Object.fromEntries(P.map((p) => [p, Math.max(0, 5.5 + 2.2 * norm())])),
        gen: any = Object.fromEntries(P.map((p) => [p, 0.6 + 0.9 * rnd()]));
      const ks: Keep[] = [];
      P.forEach((a, ai) => {
        const f = new Set<string>();
        while (f.size < 6) {
          const b = P[Math.floor(rnd() * 60)];
          if (b !== a) f.add(b);
        }
        for (const b of f)
          for (let i = 0; i < 1 + Math.floor(rnd() * 3); i++)
            if (rnd() < 0.25 + good[b] / 14) ks.push(K(a, b, ai < flat ? 10 : clip(gen[a] * good[b] + 1.2 * norm()), i));
      });
      if (ring)
        for (let i = 0; i < 40; i++) {
          ks.push(K(`x${i}`, 'cheat', 10), K('cheat', `x${i}`, 10));
        }
      const mean: any = {};
      for (const k of ks) {
        const c = (mean[k.hands[0]] ??= [0, 0]);
        c[0] += k.value;
        c[1]++;
      }
      const avg = Object.fromEntries(Object.entries(mean).map(([k, [s, n]]: any) => [k, s / n]));
      const sq = sqClosed(ks).sq;
      let a = 0,
        b = 0,
        c = 0,
        d = 0,
        m = 0;
      for (const me of P.slice(flat)) {
        const v: any = readFirst(me, ks),
          w: any = sqFrom(me, ks),
          seen = Object.keys(v);
        if (seen.length < 5) continue;
        m++;
        a += spear(good, v, seen);
        b += spear(good, w, seen);
        c += spear(good, sq, seen);
        d += spear(good, avg, seen);
        if ('cheat' in v) seenCheat++;
      }
      o.read += a / m;
      o.view += b / m;
      o.sq += c / m;
      o.avg += d / m;
    }
    return [o.read / R, o.view / R, o.sq / R, o.avg / R, seenCheat].map((x, i) => (i < 4 ? x.toFixed(2) : x));
  };
  row('agreement with who is really worth reading', "trusted average / own-view SQ / the book's SQ / plain average / times the cheat is seen");
  row('   everyone honest', run(0, false).join('  /  '));
  row('   a third give everyone 10', run(20, false).join('  /  '));
  row('   a cheat with forty made-up accounts', run(0, true).join('  /  '));
}
