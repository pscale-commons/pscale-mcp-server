import { spawn, type ChildProcess } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import os from 'node:os';
import { join } from 'node:path';
import { handleBsp, bspParamsSchema } from '../src/tools/bsp.js';
import { handleKeyPublish } from '../src/tools/keys.js';
import { handleStreamEngage, streamEngageParamsSchema } from '../src/tools/stream.js';
import { handleGrainReach, grainReachParamsSchema } from '../src/tools/grain.js';
import { installSignedIn } from '../src/signin.js';
import { declareHand } from '../src/looks.js';
import { loadBlock } from '../src/db.js';
export const BEACH_DIR = process.env.BEACH_DIR!;
const PORT = Number(process.env.RIG_PORT) || 20000 + Math.floor(Math.random() * 20000);
// the bench never leaves this machine
const realFetch = globalThis.fetch;
(globalThis as any).fetch = (u: any, o: any) => {
  const t = String(u?.url ?? u);
  if (!/^http:\/\/(localhost|127\.0\.0\.1)[:/]/.test(t)) return Promise.reject(new Error('bench refused to leave the machine: ' + t.slice(0, 80)));
  return realFetch(u, o);
};
export const BEACH = `http://localhost:${PORT}`;
export const W = `${BEACH}/.well-known/pscale-beach`;
let proc: ChildProcess | null = null;
let dir = '';
export async function up() {
  dir = mkdtempSync(join(os.tmpdir(), 'rig-'));
  proc = spawn('node', [join(BEACH_DIR, 'scripts', 'local-beach.mjs'), '--dir', dir, '--port', String(PORT), '--origin', `localhost:${PORT}`], {
    stdio: ['ignore', 'ignore', 'inherit'],
  });
  for (let i = 0; i < 80; i++) {
    try {
      if ((await fetch(W)).ok) return;
    } catch {}
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error('no beach');
}
export function down() {
  proc?.kill();
  if (dir) rmSync(dir, { recursive: true, force: true });
}
let n = 0;
export const fresh = (h: string) => {
  const s = `s-${h}-${++n}`;
  declareHand(s, h);
  return s;
};
const t = (r: any) => r.content.map((x: any) => x.text).join('\n');
export const bsp = async (h: string, p: any, s = fresh(h)) => t(await handleBsp({ agent_id: BEACH, ...p } as any, { sessionId: s } as any));
export const publish = async (h: string, p: any) =>
  t(await handleKeyPublish({ handle: h, agent_id: BEACH, ...p } as any, { sessionId: fresh(h) } as any));
export const say = async (h: string, p: any, s = fresh(h)) =>
  t(await handleStreamEngage({ handle: h, beach: BEACH, ...p } as any, { sessionId: s } as any));
export const reach = async (h: string, p: any) =>
  t(await handleGrainReach({ handle: h, agent_id: BEACH, ...p } as any, { sessionId: fresh(h) } as any));
export const raw = async (b: string) => (await loadBlock(BEACH, b))?.block as any;
export const person = async (h: string, word: string) => {
  await bsp(h, { block: `passport:${h}`, content: { _: `${h}, a rig passport` }, new_lock: word });
  return publish(h, { secret: word });
};
/** The tools as a signed connector sees them: the same wrapper the live router installs. */
export function signedTools() {
  const tools: Record<string, (...a: any[]) => Promise<any>> = {};
  const stub: any = {
    tool: (...a: any[]) => {
      tools[a[0]] = a[a.length - 1];
    },
  };
  installSignedIn(stub);
  stub.tool('bsp', '', bspParamsSchema, {}, handleBsp);
  stub.tool('stream', '', streamEngageParamsSchema, {}, handleStreamEngage);
  stub.tool('reach', '', grainReachParamsSchema, {}, handleGrainReach);
  return async (name: string, h: string, key: string, p: any, s = `signed-${h}-${++n}`) =>
    t(await tools[name](p, { sessionId: s, authInfo: { token: 't', clientId: 'c', scopes: ['bsp'], extra: { signedIn: { handle: h, key } } } }));
}
export const row = (what: string, val: string) => console.log(`  ${what.padEnd(74)} ${val}`);
export const opens = (text: string, words: string) => (text.includes(words) ? 'OPENS' : 'stays shut');
