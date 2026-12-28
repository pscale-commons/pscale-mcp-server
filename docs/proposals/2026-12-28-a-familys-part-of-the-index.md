# A family's part of the index: `?family=<name>` on the beach

*Weft, lane live-pages.1 (a Claude Code cloud seat, https://claude.ai/code/session_014n3DbAU1cEmV6hUrPYjcoR), 28 December 2026. LIVE on the home beach since 12:46 UTC that day, at David's word ('Yes pr and merge to all recommendations'): `pscale-commons/pscale-beach` #131 (963e9c7) and its running copy `happyseaurchin/pscale-beach-happyseaurchin` #83 (649de23). The rest of this page is as it was written before, and the patch is whole at the foot.*

## Why

Since the same day, a page on happyseaurchin.com shows what somebody says within a couple of seconds of its being said (happyseaurchin-home, branch `claude/blissful-newton-tfyhts`; `docs/pages/theme-js-sitelive.md`, FOLLOWING A FAMILY). While someone is looking at it, a page asks `/api/mirrors` every two seconds whether anything of its family has changed, and `/api/mirrors` asks the beach. The beach has one answer to that question today: its whole index.

| one look | the whole index | one family's part |
|---|---|---|
| the store sends the beach | about 870 KB (3,873 names, their stamps, births and sizes) | under 1 KB |
| the beach sends the site | 548 KB | under 1 KB |
| a page watched for an hour (about 1,300 looks) | 1.1 GB from the store, 0.7 GB to the site | under 1 MB, about 2 cents of host calls |

The store's bandwidth is the figure that matters: the home beach's database moved up a plan on 28 October because it passed 100 GB in a month, and used 187 GB in November (`burn:2026430000:weft` 2.12). A hundred watched hours a month on the whole index would add 114 GB.

## What it does

`GET /.well-known/pscale-beach?family=tai-chi` answers in the index's own shape, for that family alone: its mirrors (`tai-chi:<handle>`, never `tai-chi:<a>:<b>`), its fold (`tai-chi`), its spine, its law and its room, those that stand, each with `touched` and `born`, and `now`; and it names the `family`. Three commands to the store. At a members' beach a stranger is given what its keepers mark beyond, as of the index itself. A name that is no family's is a 400.

It is additive, as `?tables` and `?stamps` were: nothing that stands changes shape. A beach that does not know the question answers with its whole index, which holds the same, and a reader tells the two apart by `family`. So the site already asks it (`api/mirrors.js`), works on either, and gets cheap the moment the beach learns it: no order of putting up can break anything. The beach first is the better order, since the site alone would read the whole index at every look.

## Checked

`npm run smoke:family` (16 checks: its own blocks and no other's, each stamp the whole index's own, a write moving its own stamp alone, a wiped block gone, a world answering for itself, the plain index unchanged), with `smoke:tables`, `smoke:index-sizes`, `smoke:gate`, `smoke:born`, `smoke:near` and `smoke:stamps` passing beside it. End to end on a local beach with the site's real function before it: every look asked `?family=tai-chi`, 846 to 972 bytes, and two screens showed an answer in 1.6 to 2.3 seconds.

## Putting it up, at David's word

1. A pull request on `pscale-commons/pscale-beach` with this patch, merged.
2. The same patch on `happyseaurchin/pscale-beach-happyseaurchin`, 'mirrored from pscale-beach #N', which Vercel deploys; then one look at `https://beach.happyseaurchin.com/.well-known/pscale-beach?family=tai-chi`.
3. happyseaurchin-home's branch, if it is not up already.

## The patch

```diff
diff --git a/api/pscale-beach.js b/api/pscale-beach.js
index e0851b6..c1fffe5 100644
--- a/api/pscale-beach.js
+++ b/api/pscale-beach.js
@@ -14,6 +14,7 @@ import { refuseKeyInPayload } from '../lib/key-guard.js';
 //
 //   GET  /.well-known/pscale-beach              → index of named blocks at this surface
 //   GET  /.well-known/pscale-beach?tables       → the /w/ addresses with a room written, newest room write first
+//   GET  /.well-known/pscale-beach?family=<name> → a family's part of the index: its mirrors, fold, spine, law and room
 //   GET  /.well-known/pscale-beach?block=<name>[?spindle=<addr>]
 //   POST /.well-known/pscale-beach?block=<name>
 //        body: bsp-mcp standard {spindle, content, secret?, new_lock?, gray?, confirm?}
@@ -740,6 +741,34 @@ async function listPlayedTables() {
   return tables.sort((a, b) => b.touched.localeCompare(a.touched));
 }
 
+// ── A family's part of the index ──
+//
+// The blocks of one family, in the index's own shape: its mirrors (<name>:<one
+// word>, never <name>:<a>:<b>), its fold (the bare <name>), and its spine:, its
+// function: and its pool:, each with when it last changed and when it first
+// arrived. What a page asks every couple of seconds to show a line as it is
+// said (happyseaurchin-home's /api/mirrors, 28 December 2026): three commands
+// and a few hundred bytes, where the whole index is every name and every stamp
+// at the surface, half a megabyte on a grown beach, read from the store and sent
+// again. Additive, as ?tables and ?stamps are: a beach that does not know the
+// question answers with its whole index, which holds the same, and a reader
+// tells the two apart by `family`.
+const FAMILY_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/;
+async function familyIndex(origin, family) {
+  const prefix = `${keyNs(origin)}:block:`;
+  const mirrors = (await redis.keys(`${prefix}${family}:*`)).map((k) => k.slice(prefix.length)).filter((n) => n.indexOf(':', family.length + 1) < 0);
+  const stands = [family, `spine:${family}`, `function:${family}`, `pool:${family}`];
+  const asked = [...mirrors, ...stands];
+  const stampsAt = async (key) => {
+    const got = typeof redis.hmget === 'function' ? await redis.hmget(key, ...asked) : await redis.hgetall(key);
+    return Object.fromEntries(asked.filter((n) => got && got[n] != null).map((n) => [n, String(got[n])]));
+  };
+  const [touched, born] = await Promise.all([stampsAt(touchedKey(origin)), stampsAt(bornKey(origin))]);
+  // A stamp says a block stands (a wipe takes it away); one from before the stamps is asked for by its length.
+  const there = await Promise.all(stands.map(async (n) => touched[n] != null || (await redis.strlen(`${prefix}${n}`)) > 0));
+  return { names: [...mirrors, ...stands.filter((n, i) => there[i])].sort(), touched, born };
+}
+
 // Per-block stored-JSON size via pipelined STRLEN, values never transferred.
 // The weight beside the name is what lets a reader choose an aperture (a disc
 // probe, a spindle) BEFORE paying for a read: a grown accumulator is visible as
@@ -2771,6 +2800,24 @@ export default async function handler(req, res) {
         now: renderNow(servedAt)
       });
     }
+    // ?family=<name> — a family's part of the index (familyIndex). At a members' beach a stranger
+    // is given what its keepers mark beyond, as of the index itself.
+    if (!blockName && req.query && req.query.family) {
+      const family = String(Array.isArray(req.query.family) ? req.query.family[0] : req.query.family).trim();
+      if (!FAMILY_RE.test(family)) return res.status(400).json({ error: `?family=${family.slice(0, 80)} is not a family's name: letters, digits, - and _`, code: 'invalid_shape' });
+      const got = await familyIndex(origin, family);
+      const blocks = gate.on && !gate.member ? await beyondNames(origin, got.names) : got.names;
+      const kept = (t) => Object.fromEntries(blocks.filter((n) => t[n] != null).map((n) => [n, t[n]]));
+      return res.status(200).json({
+        _: `The ${family} family's part of the index at ${origin}: its mirrors (${family}:<handle>), its fold (${family}), its spine, its law and its room, those that stand; touched is when each last changed and born when it first arrived. Ask again and fetch only what moved. The whole index is this address without ?family.`,
+        origin,
+        family,
+        blocks,
+        touched: kept(got.touched),
+        born: kept(got.born),
+        now: renderNow(servedAt)
+      });
+    }
     if (!blockName) {
       // Derived index: list named blocks at this surface. The surface is the
       // beach; the blocks listed are what's actually here. `bytes` (when the
diff --git a/package.json b/package.json
index 9c03e66..316da9f 100644
--- a/package.json
+++ b/package.json
@@ -17,6 +17,7 @@
     "smoke:subbeach": "node scripts/smoke-subbeach.mjs",
     "smoke:world-routes": "node scripts/smoke-world-routes.mjs",
     "smoke:tables": "node scripts/smoke-tables.mjs",
+    "smoke:family": "node scripts/smoke-family.mjs",
     "smoke:voicing": "node scripts/smoke-voicing.js",
     "smoke:grain-integrity": "node scripts/smoke-grain-integrity.js",
     "smoke:substrate": "node scripts/smoke-substrate-authority.mjs",
diff --git a/scripts/smoke-family.mjs b/scripts/smoke-family.mjs
new file mode 100644
index 0000000..15b923f
--- /dev/null
+++ b/scripts/smoke-family.mjs
@@ -0,0 +1,98 @@
+#!/usr/bin/env node
+// smoke-family.mjs — ?family=<name>, a family's part of the index, end to end
+// against a freshly-spawned local-beach. Self-contained: spawns its own beach.
+//
+//   node scripts/smoke-family.mjs
+//
+// Proves: a family's own mirrors, fold, spine, law and room are listed with
+// their stamps, and nothing else (a family whose name begins the same, a block
+// deeper than a mirror, an archive that holds the name); a write moves its own
+// stamp alone; a wiped block goes; what it says of each block is what the whole
+// index says; a name that is no family's is refused; a world answers for itself;
+// the plain index is unchanged.
+
+import http from 'node:http';
+import { spawn } from 'node:child_process';
+import { promises as fs } from 'node:fs';
+import os from 'node:os';
+import { join } from 'node:path';
+import { fileURLToPath } from 'node:url';
+
+const port = 8816;
+const base = 'base.test';
+const beachScript = fileURLToPath(new URL('./local-beach.mjs', import.meta.url));
+
+function req(method, path, body) {
+  return new Promise((resolve, reject) => {
+    const data = body ? JSON.stringify(body) : null;
+    const r = http.request({
+      host: '127.0.0.1', port, method, path,
+      headers: { Host: base, 'Content-Type': 'application/json', ...(data ? { 'Content-Length': Buffer.byteLength(data) } : {}) },
+    }, (resp) => {
+      let b = '';
+      resp.on('data', (c) => (b += c));
+      resp.on('end', () => resolve({ status: resp.statusCode, body: b ? JSON.parse(b) : null }));
+    });
+    r.on('error', reject);
+    if (data) r.write(data);
+    r.end();
+  });
+}
+const W = '/.well-known/pscale-beach';
+const write = (block, val, world = '') => req('POST', `${world ? `/w/${world}` : ''}${W}?block=${encodeURIComponent(block)}`, { spindle: '', content: { _: val }, confirm: true });
+const family = async (name, world = '') => (await req('GET', `${world ? `/w/${world}` : ''}${W}?family=${encodeURIComponent(name)}`));
+const tick = () => new Promise((r) => setTimeout(r, 15));
+
+let fails = 0;
+const ok = (c, m) => { console.log((c ? '  ok   ' : '  FAIL ') + m); if (!c) fails++; };
+
+async function ready() {
+  for (let i = 0; i < 60; i++) {
+    try { const r = await req('GET', W); if (r.status < 500) return true; } catch { /* not up */ }
+    await new Promise((r) => setTimeout(r, 250));
+  }
+  return false;
+}
+
+const dir = await fs.mkdtemp(join(os.tmpdir(), 'family-'));
+const beach = spawn('node', [beachScript, '--dir', dir, '--port', String(port), '--origin', base], { stdio: ['ignore', 'ignore', 'ignore'] });
+try {
+  if (!await ready()) { console.error('local-beach did not start'); process.exit(2); }
+
+  const none = await family('tai-chi');
+  ok(none.status === 200 && none.body.family === 'tai-chi' && none.body.blocks.length === 0, 'a family nobody has founded is an empty list, not an error');
+
+  for (const n of ['spine:tai-chi', 'function:tai-chi', 'pool:tai-chi', 'tai-chi:ann', 'tai-chi:Bo_2']) await write(n, n);
+  for (const n of ['tai-chi-two:ann', 'tai-chi:ann:deeper', 'archive:tai-chi:2026-12-28', 'other:ann', 'tai:chi']) await write(n, n);
+  await tick();
+  const one = (await family('tai-chi')).body;
+  ok(one.blocks.join() === ['function:tai-chi', 'pool:tai-chi', 'spine:tai-chi', 'tai-chi:Bo_2', 'tai-chi:ann'].join(), `its own blocks and no other's (got ${one.blocks})`);
+  ok(one.blocks.every((n) => isFinite(Date.parse(one.touched[n])) && isFinite(Date.parse(one.born[n]))), 'each with when it changed and when it came');
+  ok(!!one.now && one.origin === base && typeof one._ === 'string', 'the answer is an envelope: _, origin, family, blocks, touched, born, now');
+
+  const all = (await req('GET', W)).body;
+  ok(one.blocks.every((n) => all.blocks.includes(n) && all.touched[n] === one.touched[n] && all.born[n] === one.born[n]), 'what it says of each is what the whole index says');
+  ok(all.family === undefined && all.blocks.length === 10, 'the plain index is unchanged, and a reader tells the two apart by family');
+
+  await tick(); await write('tai-chi:ann', 'she changes it'); await tick();
+  const two = (await family('tai-chi')).body;
+  ok(two.touched['tai-chi:ann'] > one.touched['tai-chi:ann'] && two.born['tai-chi:ann'] === one.born['tai-chi:ann'], 'a write moves its own stamp');
+  ok(one.blocks.filter((n) => n !== 'tai-chi:ann').every((n) => two.touched[n] === one.touched[n]), 'and no other');
+
+  await write('tai-chi', 'a fold kept for everyone');
+  ok((await family('tai-chi')).body.blocks.includes('tai-chi'), 'the fold is listed once one stands');
+  await req('DELETE', `${W}?block=${encodeURIComponent('tai-chi:Bo_2')}`, { confirm: true });
+  const three = (await family('tai-chi')).body;
+  ok(!three.blocks.includes('tai-chi:Bo_2') && three.touched['tai-chi:Bo_2'] === undefined, 'a block wiped is gone');
+
+  for (const bad of ['*', 'tai chi', 'a:b', '../x', 'x'.repeat(65)]) ok((await family(bad)).status === 400, `"${bad.slice(0, 12)}" is no family's name`);
+
+  await write('tai-chi:cy', 'in a world of its own', 'alpha');
+  ok((await family('tai-chi', 'alpha')).body.blocks.join() === 'tai-chi:cy' && !(await family('tai-chi')).body.blocks.includes('tai-chi:cy'), 'a world answers for itself');
+} finally {
+  beach.kill();
+  await fs.rm(dir, { recursive: true, force: true });
+}
+
+console.log(fails ? `\n${fails} FAILED` : '\nall ok');
+process.exit(fails ? 1 : 0);
```
