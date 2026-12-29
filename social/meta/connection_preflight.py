#!/usr/bin/env python3
"""Read-only Meta connection probe, never creates or publishes media.

Check both NOSTALGIA.EXE destinations independently. Facebook Page and
Instagram professional accounts may be owned by different Meta logins.
"""
from __future__ import annotations
import json
import os
import urllib.error
import urllib.parse
import urllib.request

API_VERSION = "v27.0"
FIELDS = {
    "instagram": ("META_IG_USER_ID", "META_IG_ACCESS_TOKEN"),
    "facebook": ("META_FB_PAGE_ID", "META_FB_PAGE_TOKEN"),
}


def _check_id(value: str) -> bool:
    return value.isascii() and value.isdigit() and 5 <= len(value) <= 40


def _graph_get(object_id: str, token: str, fields: str = "id,name,username") -> dict:
    # Authorization header keeps tokens out of the URL and API error output.
    encoded_id = urllib.parse.quote(object_id, safe="")
    query = urllib.parse.urlencode({"fields": fields})
    req = urllib.request.Request(
        f"https://graph.facebook.com/{API_VERSION}/{encoded_id}?{query}",
        headers={
            "Authorization": "Bearer " + token,
            "User-Agent": "NostalgiaExeReadOnlyPreflight/1.0",
        },
    )
    # URL uses a fixed HTTPS origin or the explicit HTTPS validation above.
    with urllib.request.urlopen(req, timeout=15) as response:  # nosec B310
        result = json.load(response)
    if not isinstance(result, dict):
        raise ValueError("unexpected Meta API response")
    return result


def status_for(platform: str, env: dict | None = None, fetch=_graph_get) -> dict:
    env = os.environ if env is None else env
    id_key, token_key = FIELDS[platform]
    object_id, token = (env.get(id_key) or "").strip(), (env.get(token_key) or "").strip()
    if not object_id or not token:
        return {"platform": platform, "status": "not_connected",
                "missing": [key for key in (id_key, token_key) if not (env.get(key) or "").strip()]}
    if not _check_id(object_id):
        return {"platform": platform, "status": "invalid_id_format"}
    try:
        data = fetch(object_id, token, "id,username" if platform == "instagram" else "id,name")
        if str(data.get("id", "")) != object_id:
            return {"platform": platform, "status": "account_id_mismatch"}
        # GitHub Actions logs on this public repository must not expose account names.
        return {"platform": platform, "status": "connected"}
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"platform": platform, "status": "connection_failed",
                "reason": ("HTTP " + str(exc.code)) if isinstance(exc, urllib.error.HTTPError) else type(exc).__name__}


def main() -> int:
    results = [status_for(platform) for platform in FIELDS]
    print(json.dumps({"readonly": True, "publishes": False, "accounts": results}, indent=2))
    if any(x["status"] != "connected" for x in results):
        print("META_GATE: connections incomplete. Do not enable unattended publishing.")
        return 2
    print("META_GATE: both account IDs verified. Publish permissions still require an exact approved private test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
