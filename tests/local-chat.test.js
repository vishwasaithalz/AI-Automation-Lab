import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { LocalChatProvider } from '../src/providers/local-chat.js';
import { runWorkflow } from '../src/workflow.js';

test('local provider is opt-in, requires model, and blocks non-loopback endpoints', () => {
  assert.throws(() => new LocalChatProvider({ model: 'test' }), /explicit/);
  for (const baseURL of ['https://example.com/v1', 'http://192.168.1.1:11434/v1', 'http://127.0.0.1:11434/v1?secret=x', 'http://user@127.0.0.1:11434/v1']) {
    assert.throws(() => new LocalChatProvider({ enabled: true, model: 'test', baseURL }), /loopback/);
  }
  assert.throws(() => new LocalChatProvider({ enabled: true, model: '' }), /LOCAL_AI_MODEL/);
});

test('workflow sends a bounded request to an actual loopback HTTP test server', async () => {
  let received;
  const server = createServer(async (req, res) => {
    let body = '';
    for await (const chunk of req) body += chunk;
    received = { method: req.method, url: req.url, body: JSON.parse(body), authorization: req.headers.authorization };
    res.setHeader('content-type', 'application/json');
    res.end(JSON.stringify({ choices: [{ message: { content: 'Synthetic server response' } }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  try {
    const provider = new LocalChatProvider({ enabled: true, model: 'synthetic:test', baseURL: 'http://127.0.0.1:' + server.address().port + '/v1' });
    const result = await runWorkflow({ prompt: 'Summarize', context: 'Synthetic context' }, provider);
    assert.equal(result.provider, 'local-chat');
    assert.equal(result.output, 'Synthetic server response');
    assert.equal(received.method, 'POST');
    assert.equal(received.url, '/v1/chat/completions');
    assert.equal(received.authorization, undefined);
    assert.equal(received.body.max_tokens, 512);
    assert.equal(received.body.stream, false);
    assert.match(received.body.messages[0].content, /Synthetic context/);
  } finally {
    server.closeAllConnections();
    await new Promise(resolve => server.close(resolve));
  }
});

test('provider errors are bounded and never include response body', async () => {
  const p = new LocalChatProvider({ enabled: true, model: 'test', fetchImpl: async () => ({ ok: false, status: 503 }) });
  await assert.rejects(p.complete({ prompt: 'test' }), /^Error: Local model returned HTTP 503$/);
  const empty = new LocalChatProvider({ enabled: true, model: 'test', fetchImpl: async () => ({ ok: true, json: async () => ({ choices: [] }) }) });
  await assert.rejects(empty.complete({ prompt: 'test' }), /empty or invalid/);
});
