# NOSTALGIA.EXE | Buffer Reels bridge

## Status, December 7, 2026

- **GitHub automation: implemented and tested.**
- **Buffer authorization: NOT CONNECTED.** An automated read-only GitHub Actions check on December 7 verified that the repository does **not** have a `BUFFER_API_KEY` Actions secret.
- **Live Reel delivery: NOT STARTED.** Never describe a generated MP4 or successful CI check as an Instagram/Facebook publication.
- Buffer is the primary Instagram + Facebook publishing route. Separate `META_IG_ACCESS_TOKEN` and `META_FB_PAGE_TOKEN` are **not** required for this integration.
- Media is uploaded directly to Buffer's current tus upload service with an `assets:write`-authorized Buffer personal API key. No extra video hosting, cloud bucket, or permanent public media URL is needed.

## Operation

[Workflow: NOSTALGIA.EXE Buffer Instagram and Facebook Reels](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-reels.yml)

Every day at 17:33 IST, for December 8 through December 21, the GitHub workflow can:
1. Check whether the Buffer API key is installed. If not, skip with an explicit notice and **no upload**.
2. Verify both connected Buffer channels are the **exact** current NOSTALGIA.EXE Instagram account and Facebook **Page**. Never use a fuzzy match.
3. Generate a distinct 20-second, vertical, yellow-headline episode from [14 original themes](../reels/themes.json), with original synthesized audio and a unique four-hashtag caption.
4. Verify MP4 media streams, upload the actual MP4 bytes to Buffer for each required organization, and queue a Reel separately for Instagram and the Facebook Page.
5. Query existing posts to avoid re-queuing an identical caption. Buffer post IDs are printed in safe receipts.
6. Retain the rendered MP4, thumbnail and metadata for three days.
7. **Stop automatically after December 21.** Further batches or a higher posting cadence require more unique approved content and another explicit change.

### One-time authorization boundary

This GitHub app can write code and workflows, **but cannot configure repository secrets**. Previous Buffer access tokens pasted in a chat are not automatically saved in GitHub. Never put a token into source code or a workflow event argument.

To authorize the bridge securely, obtain or rotate a **current** Buffer API key under [Buffer API settings](https://publish.buffer.com/settings/api). It needs permission to read account and channels, read posts, create posts, and upload assets (including `assets:write`). Buffer's free plan supports its API.

An owner with GitHub CLI authenticated can save the key **without showing it publicly** with:

```powershell
gh secret set BUFFER_API_KEY --repo vishwasaithalz/AI-Automation-Lab
```

The CLI prompts for the secret locally. Do not put the token value into the command itself or share it in chat. After that, subsequent scheduled workflow runs use it automatically.

If Buffer omits a channel's public `externalLink`, set the exact IDs as GitHub Actions variables `BUFFER_INSTAGRAM_CHANNEL_ID` and `BUFFER_FACEBOOK_CHANNEL_ID`. This avoids posting to a similarly named account. Fuzzy matching is disabled by design.

### Technical contract

- `social/buffer/bridge.py`: Python 3.12, standard library only, read-only status by default.
- `--video artifacts/nostalgia_exe_original_reel.mp4 --caption "..." --title "..."`: dry run without media upload.
- Add `--execute` for an explicit **addToQueue**, never immediate publish.
- GitHub's daily workflow sets `--execute` only on a scheduled run with the exact date and verified identity. It will not post at all without the Buffer API key.
- GraphQL endpoint: `https://api.buffer.com`.
- Native upload endpoint: `https://uploads.buffer.com/uploads` using tus, files under 100 MiB per request.
- Posting metadata: `instagram.type=reel`, `facebook.type=reel`. The Facebook and Instagram channels are separate; cross-posting is not assumed.
- Publishing requires an Instagram professional account for fully automatic posting, and a Facebook Page. Instagram personal profiles are rejected rather than silently falling back to notification posts.
- Every scheduled Buffer posting follows the connected channel's existing Buffer queue slots. A successful queue receipt is **not** proof of eventual publication. Inspect actual sent/error state in Buffer.
- Account selection uses exact public profile URLs or explicitly configured exact channel IDs. If either account is missing/disconnected, **neither** is posted.
- Existing duplicate checks include draft/scheduled/sending/sent/needs-approval statuses. The same caption is not queued twice.

### Limitations

- The 60 personal images stored on the owner's laptop are **not** present in this repository. The 14 synthetic procedural episodes are unique alternatives, not claimed to be edits of those 60 photos.
- The full previous target of 3-4 Reels/day is **not yet enabled**. The initial automatic calibration is 1 original Reel/day for 14 days, copied through Buffer to two accounts.
- GitHub Actions schedules can run late. Buffer Free queue limits and individual channel publishing permissions also apply.
- Buffer account authorization is essential; GitHub access alone does not provide access to an unrelated Buffer login session.
- Never commit Buffer API keys, Meta access tokens, or unapproved personal photos.

## Evidence

- [Automated Buffer connector tests](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-reels.yml).
- [Original procedural Reel renderer](../reels/render_nostalgia.py).
- [Buffer official authentication docs](https://developers.buffer.com/guides/authentication.html).
- [Buffer native media uploads docs](https://developers.buffer.com/guides/hosting-media.html).
