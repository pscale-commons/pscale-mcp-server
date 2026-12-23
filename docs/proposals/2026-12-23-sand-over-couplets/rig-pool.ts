export * from './rig-lib.js';
import { installSignedIn } from '../src/signin.js';
import { handlePoolEngage, poolEngageParamsSchema } from '../src/tools/pool.js';
import { BEACH } from './rig-lib.js';
const tools: any = {};
const stub: any = {
  tool: (...x: any[]) => {
    tools[x[0]] = x[x.length - 1];
  },
};
installSignedIn(stub);
stub.tool('pool', '', poolEngageParamsSchema, {}, handlePoolEngage);
let n = 0;
/** pscale_pool_engage as a signed connector (k = the hidden key) or a stranger (k = null) sees it. */
export const pool = async (h: string, k: string | null, p: any, s = `pool-${h}-${++n}`) =>
  (
    await tools.pool(
      { pool_url: BEACH, agent_id: h, ...p },
      { sessionId: s, ...(k ? { authInfo: { token: 't', clientId: 'c', scopes: ['bsp'], extra: { signedIn: { handle: h, key: k } } } } : {}) },
    )
  ).content
    .map((x: any) => x.text)
    .join('\n');
