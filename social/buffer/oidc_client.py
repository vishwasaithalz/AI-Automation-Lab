#!/usr/bin/env python3
"""GitHub Actions -> Cloudflare Workers Buffer bridge, using signed OIDC.

The Buffer API key is stored ONLY in Cloudflare Worker encrypted secrets.
No Buffer API key or OIDC bearer value is printed, committed, or sent to artifacts.
"""
from __future__ import annotations
import argparse
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

def bridge_url() -> str:
    """Use only the configured Cloudflare Worker, never an unrelated host."""
    raw = (os.getenv("CLOUDFLARE_BUFFER_WORKER_URL") or "").strip()
    if not raw:
        raise RuntimeError("Cloudflare Worker URL has not been configured")
    parsed = urllib.parse.urlparse(raw)
    hostname = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or not hostname.endswith(".workers.dev") or parsed.username or parsed.password or parsed.port:
        raise RuntimeError("Cloudflare Worker URL must use a trusted https://*.workers.dev host")
    if parsed.params or parsed.query or parsed.fragment or parsed.path not in ("", "/", "/api/bridge"):
        raise RuntimeError("Cloudflare Worker URL has an unexpected path or query")
    return "https://" + hostname + "/api/bridge"

AUDIENCE = "nostalgia-buffer-publisher"
RELEASE = "https://github.com/vishwasaithalz/AI-Automation-Lab/releases/download/nostalgia-reels-2026/"


def github_identity() -> str:
    endpoint = (os.getenv("ACTIONS_ID_TOKEN_REQUEST_URL") or "").strip()
    credential = (os.getenv("ACTIONS_ID_TOKEN_REQUEST_TOKEN") or "").strip()
    if not endpoint or not credential:
        raise RuntimeError("GitHub Actions OIDC is unavailable (requires id-token: write)")
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme != "https" or not parsed.hostname:
        raise RuntimeError("Invalid GitHub Actions OIDC endpoint")
    joiner = "&" if parsed.query else "?"
    req = urllib.request.Request(
        endpoint + joiner + urllib.parse.urlencode({"audience": AUDIENCE}),
        headers={"Authorization": "bearer " + credential},
    )
    try:
        # URL uses a fixed HTTPS origin or the explicit HTTPS validation above.
        with urllib.request.urlopen(req, timeout=12) as response:  # nosec B310
            data = json.load(response)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError("Could not retrieve signed workflow identity (" + type(exc).__name__ + ")") from None
    signed = data.get("value") or ""
    if not signed or signed.count(".") != 2:
        raise RuntimeError("Identity provider did not return a signed JWT")
    return signed


def call_bridge(action: str, item: dict | None = None) -> dict:
    payload = {"action": action}
    if item:
        payload.update(item)
    request = urllib.request.Request(
        bridge_url(),
        method="POST",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + github_identity(),
            "Content-Type": "application/json",
            "User-Agent": "NostalgiaExeOIDCPublisher/1.0",
        },
    )
    try:
        # URL uses a fixed HTTPS origin or the explicit HTTPS validation above.
        with urllib.request.urlopen(request, timeout=52) as response:  # nosec B310
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        # The Worker only sends prefiltered, non-sensitive diagnostic categories.
        # Never echo arbitrary provider-supplied bodies or credentials.
        category = ""
        try:
            payload = json.loads(exc.read(4096).decode("utf-8"))
            message = str(payload.get("reason", ""))
            import re
            safe = (
                r"^(instagram|facebook): expected one exact linked NOSTALGIA[.]EXE channel; found [0-9]+(?:; connected Facebook Pages [0-9]+)?$",
                r"^Buffer key has no connected organization$",
                r"^(instagram|facebook): channel is unavailable, disconnected or paused$",
                r"^Facebook target is not a Page$",
                r"^Instagram target cannot publish automatically$",
                r"^Buffer rejected GraphQL request$",
                r"^Unable to verify existing Buffer queue$",
                r"^Buffer queue exceeds first 100 records; pagination review required$",
                r"^Buffer pagination (?:cursor invalid|safety limit reached); no post created$",
                r"^(instagram|facebook): Buffer refused Reel queueing(?: \\((?:queue_capacity|rate_limit|permission|media|schedule|provider_rejection)\\))?$",
                r"^Cloudflare production publishing remains disabled until channel approval$",
            )
            if any(re.fullmatch(pattern, message) for pattern in safe):
                category = " - " + message
        except (ValueError, UnicodeDecodeError):
            pass
        raise RuntimeError("Cloudflare Buffer bridge refused " + action + " (HTTP " + str(exc.code) + ")" + category) from None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError("Encrypted Buffer bridge unavailable (" + type(exc).__name__ + ")") from None
    if not result.get("ok"):
        raise RuntimeError("Encrypted Buffer bridge failed operation without confirmation")
    return result


def prepare_item(path: str) -> dict:
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    index = data.get("index")
    if not isinstance(index, int) or not 1 <= index <= 60:
        raise RuntimeError("Invalid episode index")
    local = pathlib.Path(data["video"])
    name = local.name
    if not name.startswith(f"{index:02}_") or not name.endswith(".mp4"):
        raise RuntimeError("Archive filename does not match selected episode")
    caption = data["caption"]
    if "NOSTALGIA.EXE ARCHIVE " + str(index).zfill(2) + "/60" not in caption:
        raise RuntimeError("Caption is inconsistent with the archive episode")
    return {"index": index, "video_url": RELEASE + name, "caption": caption}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check", "queue"])
    parser.add_argument("--manifest")
    parser.add_argument("--require-live", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "queue" and not args.manifest:
            raise RuntimeError("Queue operation requires an exact selected MP4 manifest")
        result = call_bridge(args.action, prepare_item(args.manifest) if args.action == "queue" else None)
        if args.action == "check":
            if not (result.get("instagram") == "verified" and result.get("facebook") == "verified"):
                raise RuntimeError("Buffer destinations did not both verify")
            if args.require_live and not result.get("liveEnabled"):
                raise RuntimeError("Secure Buffer backend is not enabled for production posting")
            print("Buffer: both exact destination accounts verified via signed GitHub identity.")
            print("Live Buffer queue enabled:", bool(result.get("liveEnabled")))
        else:
            receipts = result.get("receipts") or []
            if len(receipts) != 2 or {x.get("platform") for x in receipts} != {"instagram", "facebook"}:
                raise RuntimeError("Incomplete Buffer receipt: not both verified destinations")
            for item in receipts:
                if item.get("status") not in ("queued", "already_in_buffer"):
                    raise RuntimeError("Buffer returned a non-queued status")
            print(json.dumps({"archiveIndex": result["archiveIndex"], "receipts": receipts}, indent=2))
        return 0
    except RuntimeError as exc:
        print("BUFFER OIDC: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
