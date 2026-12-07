# NOSTALGIA.EXE | Buffer publishing system

## Verified state: December 7, 2026

**GitHub automation: implemented. Actual Buffer connection: NOT AUTHORIZED. Live social posts: NOT VERIFIED.**

The two actual NOSTALGIA.EXE Instagram and Facebook pages are managed through Buffer. The integration code and GitHub Actions schedules now use Buffer's **official API**, not separate Meta access tokens or a paid social scheduler. CI checked repository environment and found `BUFFER_API_KEY` missing, so live posting is safely disabled until that one-time secret is present.

### Primary: the 60 actual photographic MP4 Reels

The December 6 CI run [NOSTALGIA.EXE full 60 MP4 batch](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47644076672) rendered **60 separate 20-second 1080x1920 H.264/AAC videos** using the owner's sixty nostalgic original-photo archive. All six batches of ten completed successfully and were stored as GitHub Actions artifacts with a thirty-day retention.

[Primary 60-video Buffer workflow](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/workflows/buffer-archive-60.yml)

- **December 8-27, 2026:** 3 distinct source-photo Reels per day, one in each slot: **09:03, 13:33 and 19:33 India time**.
- Queue the same selected video separately to the exact Instagram account and the correct Facebook **Page**. The two posts have distinct Buffer IDs.
- The selected MP4 is downloaded from the verified December 6 GitHub Actions artifact, validated again with FFprobe, checked against its manifest, then uploaded directly as bytes to Buffer's official tus service. No Vercel deployment, public media hosting, or Google Drive link needed for normal operation.
- If a GitHub artifact expires, the workflow can **attempt** to regenerate that index from the existing hosted 60-image archive using [render_archive_reels.py](../reels/render_archive_reels.py). It fails safely if the source is inaccessible.
- Distinct captions are generated from each photographed nostalgic scene with four relevant hashtags. All captions follow the no-long-dash rule.
- Previously posted or scheduled identical captions are not queued again. Channel matches are based on exact profile URLs or explicit exact IDs. Disabled, paused, or wrong accounts are rejected.
- Schedules stop automatically after December 27; further publication requires a new reviewed content batch.
- Buffer `addToQueue` does **not** prove a social platform eventually published. Verify the `sent` status from Buffer when reporting delivery.

### Optional: procedural original 14-episode series

The alternate [procedural Reel generator](../reels/render_nostalgia.py) can make fourteen distinct yellow-headline animation videos. Its [workflow](../../.github/workflows/buffer-reels.yml) is retained for **manual preview or explicitly requested tests only**; its daily schedule was removed to prevent duplicate posts against the primary 60-photo pipeline.

### Required one-time credential boundary

GitHub code and workflows can be managed through the connected GitHub app, but **Actions secret creation is not supported by that connection**. The Buffer account is not separately connected to the current chat. The API token that may have appeared in an earlier chat is not automatically present in the repository and must **never** be committed to Git history.

The Buffer personal key must be available as `BUFFER_API_KEY` in GitHub Actions secrets before queueing will begin. It should authorize `account:read`, `posts:read`, `posts:write`, `assets:write`, and, if required by the chosen API key, `assets:read`. Create/rotate it securely under [Buffer Settings > API](https://publish.buffer.com/settings/api). GitHub CLI saves it privately with:

```powershell
gh secret set BUFFER_API_KEY --repo vishwasaithalz/AI-Automation-Lab
```

The CLI prompts for the value. Never paste it into a repository file or a public GitHub issue.

### Technical details

- [Buffer GraphQL and tus uploader](bridge.py)
- [Verified archive selector](select_60.py)
- [Archive selection tests](../../tests/test_buffer_archive.py) and [Buffer channel and post tests](../../tests/test_buffer_bridge.py)
- [Buffer API docs](https://developers.buffer.com/guides/authentication.html)
- [Buffer media uploads](https://developers.buffer.com/guides/hosting-media.html)
- The official Buffer API supports video assets on both Instagram Reels and Facebook Page Reels through `metadata.instagram.type=reel` and `metadata.facebook.type=reel`.
- Media assets uploaded as bytes return IDs, so there is no need to host the scheduled video at an externally accessible URL.
- Instagram personal profiles cannot automatically publish through Buffer. If the connected target is a personal profile, the publisher fails closed instead of silently creating a notification.
- If Buffer omits a target channel's public URL, exact channel IDs can be supplied as repository variables `BUFFER_INSTAGRAM_CHANNEL_ID` and `BUFFER_FACEBOOK_CHANNEL_ID`; fuzzy name matching is intentionally disabled.

This work does not convert the user's 60 laptop files directly in the current chat; it reuses the *already verified* 60 photographic MP4 assets in GitHub Actions from the earlier completed project. No claim of a sent Reel will be made without a real Buffer success receipt.
