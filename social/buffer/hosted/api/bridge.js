'use strict';

// Secure server-side Buffer bridge for GitHub Actions. No token in Git history.
// Only signed GitHub OIDC identities from one reviewed workflow may call it.
const crypto = require('node:crypto');

const REPO = 'vishwasaithalz/AI-Automation-Lab';
const EXPECTED_WORKFLOW = REPO + '/.github/workflows/buffer-archive-60.yml@refs/heads/main';
const OIDC_ISSUER = 'https://token.actions.githubusercontent.com';
const OIDC_AUDIENCE = 'nostalgia-buffer-publisher';
const TOKEN_JWKS = OIDC_ISSUER + '/.well-known/jwks';
const API = 'https://api.buffer.com';
const UPLOAD = 'https://uploads.buffer.com/uploads/url';
const EXACT = {
  instagram: { host: 'instagram.com', slug: 'nostalgia.exe.in' },
  facebook: { host: 'facebook.com', slug: 'nostalgiaexe' },
};

function failure(reason, status = 400) {
  const error = new Error(reason);
  error.status = status;
  return error;
}

function jsonResponse(res, status, data) {
  res.status(status).setHeader('Cache-Control', 'no-store');
  return res.json(data);
}

function parseJwtPiece(str) {
  return JSON.parse(Buffer.from(str, 'base64url').toString('utf8'));
}

async function verifyGithubOidc(raw) {
  if (!raw || raw.length > 16000) throw failure('Missing GitHub OIDC identity', 401);
  const parts = raw.split('.');
  if (parts.length !== 3) throw failure('Invalid GitHub OIDC token', 401);
  let header, claims;
  try {
    header = parseJwtPiece(parts[0]);
    claims = parseJwtPiece(parts[1]);
  } catch (_) { throw failure('Malformed GitHub OIDC token', 401); }
  if (header.alg !== 'RS256' || typeof header.kid !== 'string') {
    throw failure('Unsupported identity token signing algorithm', 401);
  }
  if (claims.iss !== OIDC_ISSUER || claims.aud !== OIDC_AUDIENCE
      || claims.repository !== REPO
      || claims.repository_id !== '1441854991'
      || claims.ref !== 'refs/heads/main'
      || claims.workflow_ref !== EXPECTED_WORKFLOW
      || !['schedule', 'workflow_dispatch'].includes(claims.event_name)) {
    throw failure('Unauthorized GitHub workflow identity', 403);
  }
  const now = Math.floor(Date.now() / 1000);
  if (typeof claims.exp !== 'number' || claims.exp <= now
      || typeof claims.iat !== 'number' || claims.iat > now + 60
      || claims.iat < now - 3600
      || (typeof claims.nbf === 'number' && claims.nbf > now + 60)) {
    throw failure('Expired or future GitHub workflow identity', 401);
  }
  const keyResponse = await fetch(TOKEN_JWKS, { signal: AbortSignal.timeout(12000) });
  if (!keyResponse.ok) throw failure('GitHub signature verification unavailable', 503);
  const doc = await keyResponse.json();
  const jwk = (doc.keys || []).find(k => k.kid === header.kid && k.kty === 'RSA');
  if (!jwk) throw failure('Unknown GitHub identity signing key', 401);
  const publicKey = crypto.createPublicKey({ key: jwk, format: 'jwk' });
  const valid = crypto.verify('RSA-SHA256', Buffer.from(parts[0] + '.' + parts[1]),
    publicKey, Buffer.from(parts[2], 'base64url'));
  if (!valid) throw failure('Invalid GitHub identity signature', 401);
  return claims;
}

async function jsonFetch(url, options, label) {
  const response = await fetch(url, { ...options, signal: AbortSignal.timeout(35000) });
  if (!response.ok) {
    throw failure(label + ' rejected request (HTTP ' + response.status + ')', 502);
  }
  const content = await response.json();
  if (!content || typeof content !== 'object') {
    throw failure(label + ' returned an invalid JSON result', 502);
  }
  return { status: response.status, value: content };
}

async function graph(query, variables = {}) {
  const token = process.env.BUFFER_API_KEY;
  if (!token) throw failure('Server-side Buffer API credential not configured', 503);
  const result = await jsonFetch(API, {
    method: 'POST',
    headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }),
  }, 'Buffer GraphQL');
  if (result.value.errors?.length) {
    // Never echo provider-supplied error bodies, which may contain credentials.
    throw failure('Buffer GraphQL rejected this operation (verify key scopes and schema)', 502);
  }
  return result.value.data || {};
}

function validateUrl(url, service) {
  if (!url) return false;
  let target;
  try {
    target = new URL(String(url).startsWith('http') ? String(url) : 'https://' + String(url));
  } catch (_) { return false; }
  const host = target.hostname.toLowerCase().replace(/^www\./, '');
  const slug = target.pathname.replace(/^\/|\/$/g, '').toLowerCase();
  return target.protocol === 'https:' && host === EXACT[service].host && slug === EXACT[service].slug;
}

async function channels() {
  const organizations = (await graph('query { account { organizations { id } } }'))
    .account?.organizations || [];
  const all = [];
  for (const org of organizations) {
    const result = await graph(
      'query($input:ChannelsInput!){channels(input:$input){'
      + 'id name service type externalLink isDisconnected isLocked isQueuePaused organizationId'
      + '}}',
      { input: { organizationId: org.id } }
    );
    for (const channel of result.channels || []) all.push(channel);
  }
  const selected = {};
  for (const service of ['instagram', 'facebook']) {
    const options = all.filter(c => c.service === service && validateUrl(c.externalLink, service));
    if (options.length !== 1) throw failure(service + ': expected exactly one matching Buffer destination, found ' + options.length, 409);
    const c = options[0];
    if (c.isDisconnected || c.isLocked || c.isQueuePaused) throw failure(service + ': account is disconnected, locked or queue-paused', 409);
    if (service === 'facebook' && String(c.type).toLowerCase() !== 'page') throw failure('Facebook destination is not a Page', 409);
    if (service === 'instagram' && String(c.type).toLowerCase() === 'profile') throw failure('Instagram personal account cannot be auto-published', 409);
    selected[service] = c;
  }
  return selected;
}

async function recentPosts(organizationId, channelId, caption) {
  let after = null;
  for (let page = 0; page < 8; page++) {
    const result = await graph(
      'query($input:PostsInput!,$after:String){posts(input:$input,first:100,after:$after)'
      + '{edges{node{id text status}}pageInfo{hasNextPage endCursor}}}',
      { input: { organizationId, filter: { channelIds: [channelId] } }, after }
    );
    const posts = result.posts || {};
    const found = (posts.edges || []).find(e => e.node?.text === caption);
    if (found) return found.node.id;
    if (!posts.pageInfo?.hasNextPage || !posts.pageInfo?.endCursor) break;
    after = posts.pageInfo.endCursor;
  }
  return null;
}

async function uploadVideo(videoUrl, organizationId, filename) {
  const token = process.env.BUFFER_API_KEY;
  const result = await jsonFetch(UPLOAD, {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + token,
      'Content-Type': 'application/json',
      Prefer: 'wait=25'
    },
    body: JSON.stringify({
      url: videoUrl,
      metadata: { name: filename, organizationId }
    })
  }, 'Buffer video upload');
  const asset = result.value;
  if (!asset.id) throw failure('Buffer did not return a media asset ID', 502);
  if (asset.status === 'ready' && asset.type === 'video') return asset.id;
  if (asset.status !== 'processing') throw failure('Buffer video upload was not accepted as video', 502);
  for (let attempt = 0; attempt < 4; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 5000));
    const assets = (await graph(
      'query($input:AssetsInput!){assets(input:$input){edges{node{id status type}}}}',
      { input: { organizationId, ids: [asset.id] } }
    )).assets?.edges || [];
    const current = assets.find(e => e.node?.id === asset.id)?.node;
    if (current?.status === 'ready' && current.type === 'video') return asset.id;
    if (current?.status === 'failed') throw failure('Buffer video processing failed', 502);
  }
  throw failure('Buffer video is still processing; retry after it is ready', 503);
}

async function createPost(channel, service, assetId, caption) {
  const metadata = service === 'instagram'
    ? { instagram: { type: 'reel', shouldShareToFeed: true } }
    : { facebook: { type: 'reel' } };
  const input = {
    channelId: channel.id,
    text: caption,
    mode: 'addToQueue',
    schedulingType: 'automatic',
    assets: [{ video: { id: assetId } }],
    metadata,
    aiAssisted: true,
  };
  const result = (await graph(
    'mutation($input:CreatePostInput!){createPost(input:$input)'
    + '{__typename ... on PostActionSuccess{post{id dueAt status}}'
    + ' ... on MutationError{message}}}', { input }
  )).createPost || {};
  if (!result.post?.id) {
    // No raw provider error output in public GitHub Actions logs.
    throw failure(service + ': Buffer refused Reel creation or reached the queue limit', 502);
  }
  return { service, status: 'queued', postId: result.post.id, dueAt: result.post.dueAt || null };
}

function verifySource(body) {
  const index = Number(body.index);
  if (!Number.isInteger(index) || index < 1 || index > 60) throw failure('Invalid archive index');
  if (typeof body.caption !== 'string' || body.caption.length < 40 || body.caption.length > 1800
      || !body.caption.includes('NOSTALGIA.EXE ARCHIVE ' + String(index).padStart(2, '0') + '/60')) {
    throw failure('Caption does not match the selected archival Reel');
  }
  const prefix = 'https://github.com/' + REPO + '/releases/download/nostalgia-reels-2026/';
  if (typeof body.video_url !== 'string' || !body.video_url.startsWith(prefix)) {
    throw failure('Only immutable GitHub release media from the approved repository is accepted');
  }
  const name = body.video_url.slice(prefix.length);
  if (!new RegExp('^' + String(index).padStart(2, '0') + '_[a-z0-9-]{3,90}\\.mp4$').test(name)) {
    throw failure('Video filename and episode index do not match');
  }
  return { index, filename: name, videoUrl: body.video_url, caption: body.caption };
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return jsonResponse(res, 405, { ok: false, error: 'POST required' });
  try {
    const authorization = String(req.headers.authorization || '');
    if (!authorization.startsWith('Bearer ')) throw failure('Signed GitHub Actions identity required', 401);
    await verifyGithubOidc(authorization.slice(7));
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
    if (!body || typeof body !== 'object') throw failure('Invalid request body');
    if (body.action !== 'check' && body.action !== 'queue') throw failure('Action must be check or queue');
    const selected = await channels();
    if (body.action === 'check') {
      return jsonResponse(res, 200, { ok: true, keyConnected: true, instagram: 'verified', facebook: 'verified',
        liveEnabled: process.env.ENABLE_LIVE_BUFFER_QUEUE === 'true' });
    }
    if (process.env.ENABLE_LIVE_BUFFER_QUEUE !== 'true') {
      throw failure('Live Buffer queue is disabled until both accounts pass check', 409);
    }
    const source = verifySource(body);
    const results = [], assetsByOrg = {};
    for (const service of ['instagram', 'facebook']) {
      const channel = selected[service];
      const existing = await recentPosts(channel.organizationId, channel.id, source.caption);
      if (existing) {
        results.push({ service, status: 'already_in_buffer', postId: existing });
        continue;
      }
      if (!assetsByOrg[channel.organizationId]) {
        assetsByOrg[channel.organizationId] = await uploadVideo(source.videoUrl,
          channel.organizationId, source.filename);
      }
      results.push(await createPost(channel, service, assetsByOrg[channel.organizationId], source.caption));
    }
    return jsonResponse(res, 200, { ok: true, archiveIndex: source.index, receipts: results });
  } catch (error) {
    const status = Number.isInteger(error.status) ? error.status : 502;
    console.error('BUFFER BRIDGE:', error.message && String(error.message).slice(0, 170));
    return jsonResponse(res, status, { ok: false, reason: String(error.message || 'Buffer unavailable').slice(0, 170) });
  }
};
