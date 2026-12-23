// SQ from values, no credits. A keep: { by, thing, pass, value 1..10, hands: [first .. last] }.
export type Keep = { by: string; thing: string; pass: string; value: number; hands: string[] };
/** what each person gave each other: a keep's value, shared equally along the hands it came through (David's CHAIN) */
export function given(keeps: Keep[]) {
  const V = new Map<string, Map<string, number>>();
  const people = new Set<string>();
  for (const k of keeps) {
    const hs = [...new Set(k.hands.filter((h) => h !== k.by))];
    people.add(k.by);
    hs.forEach((h) => people.add(h));
    if (!hs.length || !(k.value > 0)) continue;
    const r = V.get(k.by) ?? V.set(k.by, new Map()).get(k.by)!;
    for (const h of hs) r.set(h, (r.get(h) ?? 0) + k.value / hs.length);
  }
  return { V, people: [...people].sort() };
}
/** THE BOOK'S SQ (Volume 3): each person's thanks as shares of what they gave, each share multiplied by its giver's received over given, again and again,
 *  until every ratio lies between 0.995 and 1.005 or fifty passes. Two things the book did not need among a team who all value each other: whoever has
 *  thanked nobody passes what they receive back to everyone alike, and each pass goes half way, which moves no answer and stops two halves swinging. */
export function sqClosed(keeps: Keep[], opt: { raw?: boolean; max?: number } = {}) {
  const { V, people } = given(keeps),
    n = people.length,
    ix = new Map(people.map((p, i) => [p, i]));
  let s = people.map(() => 1),
    passes = 0,
    settled = false;
  for (; passes < (opt.max ?? 50); passes++) {
    const r = people.map(() => 0);
    let idle = 0;
    people.forEach((p, i) => {
      const row = V.get(p);
      if (!row || !row.size) {
        idle += s[i];
        return;
      }
      const tot = [...row.values()].reduce((a, b) => a + b, 0);
      for (const [q, v] of row) r[ix.get(q)!] += (s[i] * v) / tot;
    });
    const next = opt.raw ? r : r.map((x, i) => (s[i] + x + idle / n) / 2);
    settled = next.every((x, i) => (s[i] === 0 && x === 0) || (s[i] > 0 && x / s[i] >= 0.995 && x / s[i] <= 1.005));
    s = next;
    if (settled) {
      passes++;
      break;
    }
  }
  return { sq: Object.fromEntries(people.map((p, i) => [p, s[i]])), passes, settled };
}
/** SQ AS ONE PERSON SEES IT, across any boundary: their own thanks, then the thanks of those they thanked, one step further. No whole network read, no setting to choose. */
export function sqFrom(me: string, keeps: Keep[]) {
  const { V } = given(keeps);
  const share = (p: string) => {
    const r = V.get(p);
    if (!r) return [] as [string, number][];
    const t = [...r.values()].reduce((a, b) => a + b, 0);
    return [...r].map(([q, v]) => [q, v / t] as [string, number]);
  };
  const out: any = {};
  for (const [q, a] of share(me)) {
    out[q] = (out[q] ?? 0) + a;
    for (const [z, b] of share(q)) if (z !== me) out[z] = (out[z] ?? 0) + a * b;
  }
  return out;
}
export function thingValues(keeps: Keep[]) {
  const m = new Map<string, number[]>();
  for (const k of keeps) (m.get(k.thing) ?? m.set(k.thing, []).get(k.thing)!).push(k.value);
  return Object.fromEntries(
    [...m].map(([t, v]) => {
      v.sort((a, b) => a - b);
      const h = v.length >> 1;
      return [t, v.length % 2 ? v[h] : (v[h - 1] + v[h]) / 2];
    }),
  );
}
