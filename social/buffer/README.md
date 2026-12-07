# NOSTALGIA.EXE | Cloudflare + Buffer publishing

**Status (2026-12-07):** Cloudflare Worker source committed, tests passing. Worker **not deployed** because the user's Cloudflare account/API token is not connected to GitHub Actions or to ChatGPT. Buffer account verification and live publishing have **not** happened. Do not mistake a successful GitHub render or CI test for an actual social media post.

## Architecture without Vercel

```text
60 already-rendered original photo MP4 Reels (GitHub Actions artifacts)
          |
3 India-time slots/day: 09:03, 13:33, 19:33
          |
GitHub Actions (signed short-lived OIDC identity)
          |
Cloudflare Worker: nostalgia-buffer-bridge
  + BUFFER_API_KEY [encrypted Worker secret ONLY]
  + ENABLE_LIVE_BUFFER_QUEUE=false until both channels verified
          |
Buffer official API
  + Instagram NOSTALGIA.EXE professional account
  + Facebook NOSTALGIA.EXE Page
          |
Actual queued/sent receipts (never inferred from CI status)
```

No legacy hosting provider is needed or referenced in this pipeline. An earlier unused backend was removed from GitHub, its credential in the old provider was overwritten with an invalid placeholder, and its scheduled deployment retry was cancelled. Project deletion in the old provider requires an account-owner confirmation and is not assumed complete.

## Working repository components

- [Cloudflare Worker: OIDC-verifying Buffer publisher](cloudflare/src/index.js)
- [Wrangler configuration](cloudflare/wrangler.toml)
- [Cloudflare Workers CI/deploy workflow](../../.github/workflows/cloudflare-buffer-deploy.yml)
- [Signed GitHub Actions client](oidc_client.py)
- [60-video publishing calendar](../../.github/workflows/buffer-archive-60.yml)
- [Original video selector, captions and checksum verification](select_60.py)
- [Cloudflare Worker security tests](../../tests/buffer-cloudflare.test.mjs)
- [60 verified photo-based videos from December 6](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47644076672)

The 60-source archival pipeline uses 20-second H.264/AAC MP4s in 1080 x 1920. Its three scheduled daily slots run during **December 8-27, 2026**, with distinct captions and four hashtags. It tries to reuse original GitHub Actions video artifacts and can regenerate an expired item from the project media vault. It publishes selected files as stable release assets only after the encrypted Cloudflare Worker is running and the two Buffer channels are verified.

## Required Cloudflare bootstrap (not yet satisfied)

There is currently **no Cloudflare tool connection** available in this ChatGPT session. GitHub Actions also reports no `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_ACCOUNT_ID` deployment credentials. These cannot be inferred from Cloudflare DNS or the NetMirror domain, and source files must never contain their values.

An account owner can configure the standalone Worker under **Cloudflare > Workers & Pages**, or connect the repository to Cloudflare Workers Builds:

1. Deploy `social/buffer/cloudflare/wrangler.toml` with Wrangler to the user's Cloudflare account. Its name is `nostalgia-buffer-bridge`.
2. Add `BUFFER_API_KEY` as an **encrypted Worker secret** in Cloudflare. Do not paste it into a public repository, public deployment variable, or documentation. The key previously shared in conversation should eventually be rotated.
3. Supply the actual deployed `https://<name>.<account-subdomain>.workers.dev` as the **nonsecret** GitHub Actions repository variable `CLOUDFLARE_BUFFER_WORKER_URL`. The GitHub OIDC client refuses non-Workers URLs and non-HTTPS destinations.
4. Check via the signed read-only `check` action that the exact Instagram destination is `instagram.com/nostalgia.exe.in` and exact Facebook destination is `facebook.com/nostalgiaexe`, and that both channels are connected and eligible for automated Reels.
5. Enable `ENABLE_LIVE_BUFFER_QUEUE=true` in Worker deployment configuration only after a verified channel check and a real media/upload dry run. Until then, publishing fails closed.

To deploy automatically through GitHub Actions, securely configure the **Cloudflare account-specific** `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` secrets (or the non-secret account ID variable) in the repository. [Cloudflare's official GitHub Actions guide](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/) documents this. The pipeline does not need another static GitHub secret for Buffer.

The deploy workflow skips gracefully if the Cloudflare account credentials are absent; **success means tests passed, not that a Worker was deployed**. Check the deploy job log for the explicit state.

## Safety controls

- The Worker validates a GitHub-issued RSA signature using GitHub's JWKS.
- It verifies GitHub repository ID, exact approved workflow file, `main` branch, `schedule` or `workflow_dispatch` event, issuer, audience, timestamp, and expiry.
- It never logs the Buffer API key or untrusted provider error body. Every external request is restricted to Buffer's endpoints.
- The worker selects targets by exact public profile URL or previously verified fixed Buffer channel IDs. It rejects disconnected, paused, wrong-profile and wrong-channel targets.
- Before creating a post, it queries recent Buffer posts to avoid duplicates. It refuses to publish when deduplication cannot be verified.
- It allows media only from this repository's fixed GitHub Release URL, with a filename and caption matching the requested 1-60 archive index.
- It uploads video to Buffer's official media service before attaching the returned video asset ID to the post.
- It queues separately to Instagram and Facebook, reports independent post receipts, and never claims successful publication from a mere queue entry.
- The former procedural 14-video workflow has no scheduled posting trigger, avoiding duplicate calendars.

**Current limitation:** The user granted GitHub access, not Cloudflare API access. It is possible to build, audit, and commit Cloudflare Workers code without credentials, but impossible to modify Cloudflare Worker secrets or deploy it to the account through this session without a connected Cloudflare-capable action or existing GitHub Cloudflare credentials.

## Official references

- [Cloudflare Workers configuration and encrypted secrets](https://developers.cloudflare.com/workers/configuration/secrets/)
- [Cloudflare Workers GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/)
- [Buffer media hosting and uploads](https://developers.buffer.com/guides/hosting-media.html)
- [Buffer post creation](https://developers.buffer.com/examples/create-video-post.html)
