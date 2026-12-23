// WHO IS COUNTED: read from the people's own lists, couplet:<handle>. A link stands when each names the other as a person they answer for. Start at the keeper.
export type List = Record<string, { vouched: boolean }>; // whom this list names, and whether its owner answers for them now
export function counted(lists: Record<string, List>, root: string, aside: Set<string> = new Set()) {
  const by: Record<string, string | null> = { [root]: null };
  const q = [root];
  while (q.length) {
    const a = q.shift()!;
    for (const [b, l] of Object.entries(lists[a] ?? {}))
      if (l.vouched && lists[b]?.[a]?.vouched && !(b in by) && !aside.has(b)) {
        by[b] = a;
        q.push(b);
      }
  }
  return by;
}
export const path = (by: Record<string, string | null>, h: string) => {
  const p = [h];
  while (by[p[0]]) p.unshift(by[p[0]]!);
  return p.join(' > ');
};
