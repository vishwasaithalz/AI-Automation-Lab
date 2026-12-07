// Explicit local-only OpenAI-compatible chat adapter. No hosted API fallback.
export class LocalChatProvider {
  constructor({ enabled = false, baseURL = process.env.LOCAL_AI_BASE_URL || 'http://127.0.0.1:11434/v1', model = process.env.LOCAL_AI_MODEL, fetchImpl = fetch } = {}) {
    if (!enabled) throw new Error('Local inference requires explicit --provider local');
    let url;
    try { url = new URL(baseURL); } catch { throw new Error('Invalid local model URL'); }
    if (url.protocol !== 'http:' || !['127.0.0.1', '[::1]'].includes(url.hostname) || url.username || url.password || url.search || url.hash || !url.port || !/^\/v1\/?$/.test(url.pathname)) {
      throw new Error('Use a loopback HTTP URL with explicit port and /v1 path');
    }
    if (typeof model !== 'string' || !/^[a-zA-Z0-9._:/-]{1,160}$/.test(model)) throw new Error('Set LOCAL_AI_MODEL to an installed model name');
    this.endpoint = url.origin + '/v1/chat/completions';
    this.model = model;
    this.fetch = fetchImpl;
  }

  async complete({ prompt, context = '' }) {
    let response;
    try {
      response = await this.fetch(this.endpoint, {
        method: 'POST',
        redirect: 'error',
        signal: AbortSignal.timeout(120000),
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          model: this.model,
          messages: [{ role: 'user', content: prompt + (context ? '\n\nContext:\n' + context : '') }],
          max_tokens: 512,
          stream: false
        })
      });
    } catch { throw new Error('Local model request failed; check the local server and timeout'); }
    if (!response.ok) throw new Error('Local model returned HTTP ' + response.status);
    let data;
    try { data = await response.json(); } catch { throw new Error('Local model returned invalid JSON'); }
    const output = data?.choices?.[0]?.message?.content;
    if (typeof output !== 'string' || !output.trim()) throw new Error('Local model returned empty or invalid output');
    return { provider: 'local-chat', output };
  }
}
