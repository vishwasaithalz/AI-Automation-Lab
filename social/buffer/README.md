# NOSTALGIA.EXE | Cloudflare + Buffer publishing

**Current state (7 December 2026):** Cloudflare Worker **deployed** in the `Nostalgia.exe` Cloudflare account; `BUFFER_API_KEY` installed as an **encrypted Worker secret**; public Worker endpoint **enabled**. Signed GitHub Actions OIDC read-only checks have verified **both** Buffer destinations. The Worker is configured with `ENABLE_LIVE_BUFFER_QUEUE=true`, while all `push` events remain read-only. Actual social posting awaits the first scheduled run; no post is described as delivered without Buffer receipts.

## Production architecture

```text
60 previously rendered original-photo MP4 Reels (GitHub Actions artifacts)
        |
3 daily IST slots: 09:03, 13:33, 19:33 (December 8-27, 2026)
        |
Signed GitHub Actions workflow (OIDC, short-lived token)
        |
Cloudflare Worker: nostalgia-buffer-bridge
https://nostalgia-buffer-bridge.nostalgia-exe.workers.dev
        |               |
Encrypted Buffer key   Public streaming /media/*.mp4 video proxy
        |               | -> fixed original GitHub Release MP4
        +---------------+
                        |
Buffer GraphQL createPost(addToQueue)
                        |
Instagram Nostalgia.EXE + Facebook Nostalgia.EXE Page
```

The full pipeline is hosted on **GitHub + Cloudflare + Buffer**. No other hosting provider is used for these Reels.

## Real verification evidence

- [Original six batches of 10 videos, all 60 successful](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47644076672)
- [Signed GitHub OIDC channel check, succeeded after exact Facebook Page resolution](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47823429566)
- [Production GitHub Reel workflow](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-archive-60.yml)
- [Worker source](cloudflare/src/index.js) and [deployment config](cloudflare/wrangler.toml)
- [Local client](oidc_client.py) and [unit tests](../../tests/buffer-cloudflare.test.mjs)

## Scheduling and posting rules

- **December 8-27 only**, with one of the 60 unique source-photo Reels in each scheduled slot.
- **09:03, 13:33, 19:33 IST**, three Reels daily per platform, as Buffer queue capacity allows.
- The original selected MP4 is verified with FFprobe before use.
- Scheduled GitHub Actions uploads a named original MP4 to the public GitHub Release `nostalgia-reels-2026`, if the immutable asset does not already exist.
- Buffer uses its currently documented API format: `createPost` with `assets: [{video:{url: ...}}]`; **Buffer does not support a direct media-upload endpoint**. The Cloudflare Worker serves a direct, public, stable MP4 URL under `/media/`, streaming only approved source files from the repository's release assets.
- Each Reel has a unique, original caption with four relevant hashtags.
- Posts go into the existing Buffer account queue (not forced immediate publication).
- Before attempting a post, the Worker checks for an identical caption to avoid duplicate schedule entries. If it cannot confidently check, it fails rather than guessing.
- A Buffer queue receipt is not proof of a sent Reel. Social delivery must be verified separately via a `sent` post status or the social platform.

## Account security

- The Buffer key exists only in Cloudflare's encrypted Worker secret configuration, not in GitHub files, CI logs, or deployment vars. This key has appeared in chat, so **rotate it after the integration is stable**.
- Worker verifies GitHub's RSA-signed OIDC JWT, repository identity, exact workflow path, `main`, issuer, audience, expiration and event type.
- Push-triggered checks can **only read channel status**, never queue a post. Only a signed scheduled or approved manual workflow may invoke the queue action.
- Target Instagram account is matched by exact public URL (`instagram.com/nostalgia.exe.in`).
- Target Facebook Page is matched by exact public URL (`facebook.com/nostalgiaexe`) or the single Page named exactly `Nostalgia.EXE` when Buffer exposes a numeric Page URL instead of its public vanity URL.
- Wrong accounts, personal Facebook profiles, disconnected, paused, or locked channels are rejected. Page matching must return **exactly one** choice.
- The API never returns provider credentials or raw Buffer GraphQL failure payloads to the CI log.

## Operational limits

- Cloudflare Worker's direct public MP4 proxy depends on the public release assets remaining available. If an asset cannot be retrieved, publishing should fail; no invisible media substitution is allowed.
- Free Buffer plan queue capacity, daily scheduling rules, and Instagram Professional eligibility still apply.
- GitHub Actions scheduled jobs can run late. Queue and send timestamps can differ.
- A channel may become disconnected or lose posting permissions. Each scheduled run must pass the read-only credential and destination checks before attempting an upload or post.
- A previous unrelated hosting project's permanent deletion remains a separate account-owner confirmation, not part of this pipeline.
- Cloudflare Worker source changes can be deployed directly through the connected Cloudflare plugin. The GitHub Wrangler workflow is a fallback that requires its own scoped deployment credentials; do not mistake a skipped Wrangler job for a failure of the already deployed Worker.

## References

- [Cloudflare Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/)
- [Buffer API account-scoped authorization](https://developers.buffer.com/guides/authentication.html)
- [Buffer public video URL requirements](https://developers.buffer.com/guides/hosting-media.html)
- [Buffer video-post creation](https://developers.buffer.com/examples/create-video-post.html)
