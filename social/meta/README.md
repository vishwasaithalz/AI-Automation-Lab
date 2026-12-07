# Free-first Meta Reel publishing

This folder contains the direct Meta Graph API path for NOSTALGIA.EXE.

## Why this exists

The previous third-party publishing connector is subscription-blocked. This path uses Meta's own API and GitHub Actions instead of requiring a paid social scheduler.

## Current scope

- Instagram professional-account Reel publishing.
- Graph API v27.0.
- Dry run by default.
- Live writes require an explicit workflow input plus encrypted repository secrets.
- No access token is written to source code, logs, generated media or artifacts.
- The publisher accepts only a public HTTPS video URL. A GitHub Actions artifact alone is not enough because Meta must fetch the video itself.
- Facebook Page Reel publishing is deliberately separate until the actual Page token and upload flow are verified against the owner account.

## Required one-time secrets

Add these in GitHub repository Settings, Secrets and variables, Actions:

- `META_IG_USER_ID`
- `META_IG_ACCESS_TOKEN`

The token must have the permissions required by the Meta app and Instagram professional account for content publishing. Never commit the token.

## Use

Open the GitHub Actions workflow named `NOSTALGIA.EXE Meta Reel publisher`.

1. Paste the exact approved public HTTPS MP4 URL.
2. Paste the approved caption.
3. Leave `execute` false for the first run.
4. Review the dry-run receipt.
5. Run again with `execute` true only when the exact media and caption are approved.

## Safety boundary

This workflow does not generate media, buy credits, delete old posts, or schedule itself. It publishes only the exact URL and caption supplied to a manual workflow dispatch when live execution is explicitly enabled.

## December 7 connection checkpoint (NEXT)

The actual NOSTALGIA.EXE Instagram and Facebook identities are on **different login emails**. That is okay for separate credential checks; do not assume an Instagram token can publish for the Facebook Page or vice versa. The Facebook destination also needs its own implemented and verified Reel uploader before any FB publication.

A new **read-only** connection check is available:
https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/meta-connections.yml

It never publishes anything. It needs exactly these *GitHub Actions secret names*, without token values appearing in code or logs:
- `META_IG_USER_ID`: numeric Instagram professional account ID.
- `META_IG_ACCESS_TOKEN`: token authorized for that Instagram professional account with applicable content-publishing scope.
- `META_FB_PAGE_ID`: numeric Facebook Page ID for NOSTALGIA.EXE.
- `META_FB_PAGE_TOKEN`: Page access token authorized for that Page.

Secrets settings: https://github.com/vishwasaithalz/AI-Automation-Lab/settings/secrets/actions

After account owner obtains these using Meta's official login, run `NOSTALGIA.EXE Meta connections read-only check` via **Actions > Run workflow**. The check confirms each provided token can read the exact numeric account ID. It does **not** by itself establish publishing permissions, approve content, or post a Reel.

Instagram must be a Professional (Business or Creator) account, with valid permission for its actual Meta login flow; Page-linked requirements apply for the Facebook Login route. Meta must be able to retrieve the final approved video from a public HTTPS URL. A GitHub Actions artifact URL, local file path, or temporary browser preview is not a publishable media URL.

The existing `NOSTALGIA.EXE Meta Reel publisher` workflow remains an explicitly triggered, exact-URL-and-caption **Instagram-only** publisher with dry-run default. Its caption and URL are now passed via environment variables rather than interpolated in shell source (command injection hardening).

**No unattended live Meta publishing is enabled until:** the separate identities are authenticated, exact videos and captions receive their release-gate approval, durable public HTTPS video hosting is configured, live duplicate checks are present, and both publishers pass one live validation. Previously approved previews or content batches do not automatically authorize a different media checksum or publication.
