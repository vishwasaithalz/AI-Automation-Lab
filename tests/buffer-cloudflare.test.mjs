import test from 'node:test';
import assert from 'node:assert/strict';
import worker, {
  exactDestination,
  verifiedMediaPayload,
  verifyGithubIdentity
} from '../social/buffer/cloudflare/src/index.js';

test('Instagram uses exact configured NOSTALGIA.EXE channel', () => {
  assert.equal(exactDestination('https://www.instagram.com/nostalgia.exe.in/', 'instagram'), true);
  assert.equal(exactDestination('https://www.instagram.com/nostalgia.exe.fake/', 'instagram'), false);
  assert.equal(exactDestination('https://instagram.com.evil.test/nostalgia.exe.in', 'instagram'), false);
  assert.equal(exactDestination('http://instagram.com/nostalgia.exe.in', 'instagram'), false);
});

test('Facebook uses the exact page, not a personal account', () => {
  assert.equal(exactDestination('https://www.facebook.com/nostalgiaexe/', 'facebook'), true);
  assert.equal(exactDestination('https://www.facebook.com/nostalgiaexe-fan/', 'facebook'), false);
});

test('only official archive release media URL with matching index passes', () => {
  const good = {
    index: 1,
    caption: 'NOSTALGIA.EXE ARCHIVE 01/60 One childhood memory of growing up in India. #NostalgiaEXE',
    video_url: 'https://github.com/vishwasaithalz/AI-Automation-Lab/releases/download/nostalgia-reels-2026/01_white-shoe-sunday.mp4'
  };
  assert.equal(verifiedMediaPayload(good).index, 1);
  assert.throws(() => verifiedMediaPayload({...good, index:2}));
  assert.throws(() => verifiedMediaPayload({...good, caption:'Other caption'}));
  assert.throws(() => verifiedMediaPayload({...good, video_url:'https://evil.test/01_white-shoe-sunday.mp4'}));
  assert.throws(() => verifiedMediaPayload({...good, video_url:good.video_url+'?secret=1'}));
});

test('unsigned and malformed GitHub identities cannot reach Buffer', async () => {
  await assert.rejects(verifyGithubIdentity(''), /Signed GitHub identity/);
  await assert.rejects(verifyGithubIdentity('Bearer abc'), /Invalid identity format/);
  let result = await worker.fetch(new Request('https://bridge.example/api/bridge', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({action:'check'})
  }), {ENABLE_LIVE_BUFFER_QUEUE:'false'});
  assert.equal(result.status, 401);
  assert.equal((await result.json()).ok, false);
});

test('Worker only accepts POST at its bridge endpoint', async () => {
  const result = await worker.fetch(new Request('https://bridge.example/api/bridge', {
    method:'GET'
  }), {});
  assert.equal(result.status, 404);
});

test('Worker contains no source control Buffer key or Vercel dependency', async () => {
  const fs = await import('node:fs/promises');
  const content = await fs.readFile(new URL('../social/buffer/cloudflare/src/index.js', import.meta.url), 'utf8');
  assert.equal(content.includes('vercel.app'),false);
  assert.equal(content.includes('NKE2yLt5h'),false);
  assert.equal(content.includes('env.BUFFER_API_KEY'),true);
});
