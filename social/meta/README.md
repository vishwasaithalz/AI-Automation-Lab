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
