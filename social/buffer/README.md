# NOSTALGIA.EXE | Secure Buffer publishing

## Operational status, December 7, 2026

- **Original videos:** 60 photographic 20-second MP4s, rendered and independently checked in six successful CI batches on December 6.
- **GitHub automation:** scheduled three times daily at 09:03, 13:33 and 19:33 IST from December 8 through 27; exact source media and channel safeguards implemented.
- **Buffer API key:** received with authorization and stored in **Vercel encrypted production environment**, project `nostalgia-buffer-secure-bridge` (team `yyyh1`). There is no Buffer API key in GitHub source code, GitHub Actions inputs, or repository secrets.
- **Runtime:** GitHub Actions calls [a private Buffer backend](hosted/api/bridge.js) with short-lived signed GitHub OIDC credentials from the exact approved workflow. It is limited to the two intended NOSTALGIA.EXE social channels.
- **Remaining blocker:** Vercel returned `402 payment_required`, free-tier API deployments-per-day cap 100, with a 24-hour retry. **The new backend is not deployed. Buffer account lookup has not yet been tested, and no Reels have been queued or sent.**
- **Live gate:** the Vercel environment setting `ENABLE_LIVE_BUFFER_QUEUE` is `false`. The GitHub workflow performs a signed read-only check before releasing media, and refuses to proceed if the backend is not deployed or the live gate is off. Do not call that a publishing success.

### Primary video pipeline

[GitHub Actions | 60 original photo Reels](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-archive-60.yml)

Each original MP4 is retrieved from the verified [December 6 run](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47644076672), or regenerated from the original hosted image vault if an artifact expires. The pipeline checks MP4 codecs, 1080x1920 dimensions and 15-30 second runtime, selects a unique caption, and would upload the confirmed video to a stable, non-expiring public GitHub Release asset only after the encrypted Buffer backend has authenticated both channels and confirmed live activation. It then submits that URL to Buffer's official video upload service and requests a queue entry for each approved account.

Captions use four relevant hashtags and no long dashes. Wrong identities, paused channels, missing authorizations, and unexpected media inputs fail closed.

The earlier 14-episode procedural Reel workflow stays available for manual creative previews only. It has no daily schedule, preventing duplicate posting attempts.

### Security and identity

- GitHub Actions requests an OIDC token for audience `nostalgia-buffer-publisher`.
- The server verifies its RSA signature using GitHub's key set; it then enforces the exact repository ID, main branch, workflow filename and allowed event types.
- No Buffer API key is placed in GitHub releases, artifacts, workflow logs, or any public source.
- Media URLs and file names must match this project's fixed GitHub Release location and archive index.
- Two distinct Buffer channel IDs will be verified against `instagram.com/nostalgia.exe.in` and `facebook.com/nostalgiaexe`; no fuzzy matching.
- Duplicate captions from previous scheduled or sent posts are detected before queueing.
- Any public Reel publication status must be verified from Buffer's actual `sent` status. A successful queue receipt does not mean a social platform published it.
- The Vercel project is configured to require Vercel login on preview deployments; production function calls are themselves protected by signed GitHub OIDC.

### Next action already scheduled

The free-tier deployment cap blocks an immediate Vercel deployment. A single scheduled ChatGPT automation will retry Vercel deployment after the limit's 24-hour window and perform read-only checks. It must not enable live publishing without verified Buffer authorization and functional release media links. This task contains no API key.

[Secure hosted backend code](hosted/api/bridge.js) · [Signed GitHub client](oidc_client.py) · [Offline API tests](../../tests/buffer-backend.test.cjs) · [60-Reel video selector](select_60.py)

The verified source assets already exist; the remaining gap is **deployment and actual Buffer account authorization**, not GitHub code creation.
