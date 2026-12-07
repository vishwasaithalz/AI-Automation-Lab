// NOSTALGIA.EXE: Cloudflare Workers bridge. No Vercel, no browser token exposure.
// Deploy using Wrangler, then add BUFFER_API_KEY as an encrypted Worker secret.
// Only valid GitHub Actions OIDC identities from the reviewed main-branch workflow
// can check channels or queue the owner's original 60 photographic Reels.

const OWNER = 'vishwasaithalz/AI-Automation-Lab';
const EXPECTED_WORKFLOW = OWNER + '/.github/workflows/buffer-archive-60.yml@refs/heads/main';
const ISSUER = 'https://token.actions.githubusercontent.com';
const AUDIENCE = 'nostalgia-buffer-publisher';
const JWKS_URL = ISSUER + '/.well-known/jwks';
const BUFFER_API = 'https://api.buffer.com';
const BUFFER_UPLOAD = 'https://uploads.buffer.com/uploads/url';
const MEDIA_PREFIX = 'https://github.com/' + OWNER + '/releases/download/nostalgia-reels-2026/';
const DESTINATIONS = {
  instagram: { host: 'instagram.com', slug: 'nostalgia.exe.in' },
  facebook: { host: 'facebook.com', slug: 'nostalgiaexe' },
};

class BridgeError extends Error {
  constructor(message, status = 400) { super(message); this.status = status; }
}

const fault = (message, status) => { throw new BridgeError(message, status); };

function response(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

function decodeJwtPart(part) {
  const normalized = part.replace(/-/g, '+').replace(/_/g, '/');
  const raw = atob(normalized);
  const bytes = Uint8Array.from(raw, c => c.charCodeAt(0));
  return JSON.parse(new TextDecoder().decode(bytes));
}

function decodeJwtSignature(part) {
  return Uint8Array.from(atob(part.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
}

export async function verifyGithubIdentity(authorization) {
  if (!authorization.startsWith('Bearer ') || authorization.length > 16000) {
    fault('Signed GitHub identity required', 401);
  }
  const raw = authorization.slice(7);
  const parts = raw.split('.');
  if (parts.length !== 3) fault('Invalid identity format', 401);
  let header, claims, signature;
  try {
    header = decodeJwtPart(parts[0]);
    claims = decodeJwtPart(parts[1]);
    signature = decodeJwtSignature(parts[2]);
  } catch (_) { fault('Malformed GitHub identity', 401); }

  const now = Math.floor(Date.now() / 1000);
  const audienceOK = claims.aud === AUDIENCE
    || (Array.isArray(claims.aud) && claims.aud.includes(AUDIENCE));
  if (header.alg !== 'RS256' || !header.kid
      || claims.iss !== ISSUER || !audienceOK
      || claims.repository !== OWNER
      || String(claims.repository_id) !== '1441854991'
      || claims.workflow_ref !== EXPECTED_WORKFLOW
      || claims.ref !== 'refs/heads/main'
      || !['push', 'schedule', 'workflow_dispatch'].includes(claims.event_name)) {
    fault('Unauthorized workflow identity', 403);
  }
  if (typeof claims.exp !== 'number' || claims.exp <= now
      || typeof claims.iat !== 'number' || claims.iat < now - 3600 || claims.iat > now + 60
      || (typeof claims.nbf === 'number' && claims.nbf > now + 60)) {
    fault('Expired workflow identity', 401);
  }

  const keysResponse = await fetch(JWKS_URL, { signal: AbortSignal.timeout(12000) });
  if (!keysResponse.ok) fault('GitHub signing keys temporarily unavailable', 503);
  const keyList = await keysResponse.json();
  const jwk = (keyList.keys || []).find(k => k.kid === header.kid && k.kty === 'RSA');
  if (!jwk) fault('Unknown identity signing key', 401);
  const cryptoKey = await crypto.subtle.importKey('jwk', jwk, {
    name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256'
  }, false, ['verify']);
  const message = new TextEncoder().encode(parts[0] + '.' + parts[1]);
  const valid = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', cryptoKey, signature, message);
  if (!valid) fault('Invalid identity signature', 401);
  return { repository: claims.repository, workflow: claims.workflow_ref, event: claims.event_name };
}

export function exactDestination(link, service) {
  const target = DESTINATIONS[service];
  if (!target || !link) return false;
  let u;
  try { u = new URL(String(link)); } catch (_) { return false; }
  return u.protocol === 'https:'
    && u.hostname.toLowerCase().replace(/^www\./, '') === target.host
    && u.pathname.replace(/^\/+|\/+$/g, '').toLowerCase() === target.slug;
}

export function verifiedMediaPayload(data) {
  if (!data || typeof data !== 'object') fault('JSON object required');
  const index = Number(data.index);
  if (!Number.isInteger(index) || index < 1 || index > 60) fault('Invalid photo-archive index');
  const code = String(index).padStart(2, '0');
  if (typeof data.caption !== 'string'
      || data.caption.length < 45 || data.caption.length > 1800
      || !data.caption.includes('NOSTALGIA.EXE ARCHIVE ' + code + '/60')) {
    fault('Caption does not identify the original archive episode');
  }
  if (typeof data.video_url !== 'string' || !data.video_url.startsWith(MEDIA_PREFIX)) {
    fault('Video must use the authorized permanent GitHub release URL');
  }
  const filename = data.video_url.slice(MEDIA_PREFIX.length);
  if (!new RegExp('^' + code + '_[a-z0-9-]{3,90}\\.mp4$').test(filename)) {
    fault('Video name and archive index do not match');
  }
  return { index, filename, caption: data.caption, videoUrl: data.video_url };
}

async function bufferGraph(env, query, variables = {}) {
  if (!env.BUFFER_API_KEY) fault('Buffer secret has not been configured on Cloudflare', 503);
  let result;
  try {
    const answer = await fetch(BUFFER_API, {
      method: 'POST',
      headers: { Authorization: 'Bearer ' + env.BUFFER_API_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, variables }),
      signal: AbortSignal.timeout(25000),
    });
    if (!answer.ok) fault('Buffer GraphQL returned HTTP ' + answer.status, 502);
    result = await answer.json();
  } catch (err) {
    if (err instanceof BridgeError) throw err;
    fault('Buffer GraphQL is temporarily unavailable', 502);
  }
  // No provider bodies printed: they may echo identifiers, secrets or query fragments.
  if (!result || result.errors?.length) fault('Buffer rejected GraphQL request', 502);
  return result.data || {};
}

async function matchedChannels(env) {
  const account = await bufferGraph(env, 'query { account { organizations { id } } }');
  const orgs = account.account?.organizations || [];
  if (!orgs.length) fault('Buffer key has no connected organization', 409);
  const channels = [];
  for (const org of orgs) {
    if (!/^[a-zA-Z0-9_-]{3,100}$/.test(String(org.id))) continue;
    const query = 'query { channels(input:{organizationId:' + JSON.stringify(org.id)
      + '}) {id name service type externalLink isDisconnected isLocked isQueuePaused} }';
    const result = await bufferGraph(env, query);
    for (const c of result.channels || []) channels.push({ ...c, organizationId: org.id });
  }
  const chosen = {};
  for (const service of ['instagram', 'facebook']) {
    const exactId = String(service === 'instagram'
      ? env.BUFFER_INSTAGRAM_CHANNEL_ID || '' : env.BUFFER_FACEBOOK_CHANNEL_ID || '');
    const candidates = channels.filter(c => String(c.service).toLowerCase() === service
      && (exactId ? String(c.id) === exactId : exactDestination(c.externalLink, service)));
    if (candidates.length !== 1) {
      fault(service + ': expected one exact linked NOSTALGIA.EXE channel; found '
        + candidates.length, 409);
    }
    const channel = candidates[0];
    if (channel.isDisconnected || channel.isLocked || channel.isQueuePaused) {
      fault(service + ': channel is unavailable, disconnected or paused', 409);
    }
    if (service === 'facebook' && String(channel.type).toLowerCase() !== 'page') {
      fault('Facebook target is not a Page', 409);
    }
    if (service === 'instagram' && String(channel.type).toLowerCase() === 'profile') {
      fault('Instagram target cannot publish automatically', 409);
    }
    chosen[service] = channel;
  }
  return chosen;
}

async function matchingExistingPost(env, channel, caption) {
  // Fail closed on a schema mismatch; never assume the post is absent.
  const input = '{organizationId:' + JSON.stringify(channel.organizationId)
    + ',filter:{channelIds:[' + JSON.stringify(channel.id) + ']}}';
  const query = 'query {posts(first:100,input:' + input
    + '){edges{node{id text}}pageInfo{hasNextPage endCursor}}}';
  const result = await bufferGraph(env, query);
  const list = result.posts;
  if (!list) fault('Unable to verify existing Buffer queue', 502);
  const existing = (list.edges || []).find(edge => edge.node?.text === caption);
  if (existing) return existing.node.id;
  if (list.pageInfo?.hasNextPage) {
    // We cannot guarantee deduplication without checking every page.
    fault('Buffer queue exceeds first 100 records; pagination review required', 409);
  }
  return null;
}

async function uploadedAsset(env, mediaUrl, org, name) {
  const headers = {
    Authorization: 'Bearer ' + env.BUFFER_API_KEY,
    'Content-Type': 'application/json',
    Prefer: 'wait=30',
  };
  let response;
  try {
    response = await fetch(BUFFER_UPLOAD, {
      method: 'POST', headers,
      body: JSON.stringify({ url: mediaUrl, metadata: { name, organizationId: org } }),
      signal: AbortSignal.timeout(45000),
    });
  } catch (_) { fault('Buffer media importer is unavailable', 502); }
  if (!response.ok) fault('Buffer media upload returned HTTP ' + response.status, 502);
  const asset = await response.json();
  if (!asset.id) fault('Buffer did not return an asset ID', 502);
  if (asset.type === 'video' && asset.status === 'ready') return asset.id;
  if (asset.status === 'failed') fault('Buffer rejected video media', 422);
  if (asset.status !== 'processing') fault('Unexpected Buffer media upload state', 502);

  // Buffer's documented assets query handles 202/processing responses.
  for (let attempt = 0; attempt < 4; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 5000 * (attempt + 1)));
    const input = '{organizationId:' + JSON.stringify(org) + ',ids:[' + JSON.stringify(asset.id) + ']}';
    const result = await bufferGraph(env,
      'query {assets(input:' + input + '){edges{node{id status type}}}}');
    const state = (result.assets?.edges || []).find(x => x.node?.id === asset.id)?.node;
    if (state?.status === 'ready' && state.type === 'video') return asset.id;
    if (state?.status === 'failed') fault('Buffer could not process video', 422);
  }
  fault('Buffer media still processing; retry later', 503);
}

async function createPost(env, channel, service, asset, caption) {
  const input = {
    channelId: channel.id,
    text: caption,
    mode: 'addToQueue',
    schedulingType: 'automatic',
    aiAssisted: true,
    assets: [{ video: { id: asset } }],
    metadata: service === 'instagram'
      ? { instagram: { type: 'reel', shouldShareToFeed: true } }
      : { facebook: { type: 'reel' } },
  };
  const query = 'mutation($input:CreatePostInput!){createPost(input:$input){'
    + '__typename ... on PostActionSuccess{post{id dueAt}}'
    + ' ... on MutationError{message}}}';
  const result = (await bufferGraph(env, query, { input })).createPost;
  if (!result?.post?.id) fault(service + ': Buffer refused Reel queueing', 409);
  return { platform: service, status: 'queued', postId: result.post.id,
    dueAt: result.post.dueAt || null };
}

async function processRequest(request, env) {
  if (request.method !== 'POST' || new URL(request.url).pathname !== '/api/bridge') {
    return response(404, { ok: false, error: 'Not found' });
  }
  try {
    const identity = await verifyGithubIdentity(request.headers.get('authorization') || '');
    if (Number(request.headers.get('content-length') || 0) > 8192) {
      fault('Payload too large', 413);
    }
    let input;
    try { input = await request.json(); } catch (_) { fault('Malformed JSON request', 400); }
    if (input?.action !== 'check' && input?.action !== 'queue') {
      fault('Unsupported request action');
    }
    const chosen = await matchedChannels(env);
    if (input.action === 'check') {
      return response(200, { ok: true, provider: 'cloudflare',
        instagram: 'verified', facebook: 'verified',
        liveEnabled: env.ENABLE_LIVE_BUFFER_QUEUE === 'true' });
    }
    if (identity.event === 'push') fault('Push CI may only verify, never queue', 403);
    if (env.ENABLE_LIVE_BUFFER_QUEUE !== 'true') {
      fault('Cloudflare production publishing remains disabled until channel approval', 409);
    }
    const item = verifiedMediaPayload(input);
    const receipts = [], uploaded = {};
    for (const service of ['instagram', 'facebook']) {
      const channel = chosen[service];
      const existing = await matchingExistingPost(env, channel, item.caption);
      if (existing) {
        receipts.push({ platform: service, status: 'already_in_buffer', postId: existing });
        continue;
      }
      if (!uploaded[channel.organizationId]) {
        uploaded[channel.organizationId] = await uploadedAsset(env,
          item.videoUrl, channel.organizationId, item.filename);
      }
      receipts.push(await createPost(env, channel, service,
        uploaded[channel.organizationId], item.caption));
    }
    return response(200, { ok: true, archiveIndex: item.index, receipts });
  } catch (err) {
    const code = err instanceof BridgeError ? err.status : 502;
    const message = err instanceof BridgeError ? err.message : 'Provider or Worker unavailable';
    // Never print key material or raw external error response to logs.
    return response(code, { ok: false, reason: message });
  }
}

export default {
  async fetch(request, env) { return processRequest(request, env); },
};
