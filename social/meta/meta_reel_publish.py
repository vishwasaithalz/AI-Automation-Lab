#!/usr/bin/env python3
"""Publish an approved public video URL as an Instagram Reel through Meta Graph API.

Dry run is the default. Live publishing requires --execute plus encrypted
META_IG_USER_ID and META_IG_ACCESS_TOKEN environment variables.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

GRAPH_VERSION = "v27.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"
TERMINAL_FAILURES = {"ERROR", "EXPIRED"}


class MetaPublishError(RuntimeError):
    pass


@dataclass(frozen=True)
class PublishConfig:
    ig_user_id: str
    access_token: str


def _https_url(value: str) -> str:
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        raise argparse.ArgumentTypeError("video URL must be a public https URL")
    return value


def _request_json(url: str, *, data: dict[str, str] | None = None) -> dict:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "graph.facebook.com" or parsed.username or parsed.password:
        raise MetaPublishError("Untrusted Meta destination")
    body = urllib.parse.urlencode(data).encode("utf-8") if data is not None else None
    request = urllib.request.Request(
        url,
        data=body,
        method="POST" if data is not None else "GET",
        headers={"User-Agent": "Nostalgia-Exe-Publisher/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:  # nosec B310
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise MetaPublishError(f"Meta API HTTP {exc.code}: {raw[:600]}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise MetaPublishError(f"Meta API request failed: {type(exc).__name__}") from exc

    if isinstance(payload, dict) and payload.get("error"):
        error = payload["error"]
        message = error.get("message", "Meta API error") if isinstance(error, dict) else str(error)
        raise MetaPublishError(message)
    if not isinstance(payload, dict):
        raise MetaPublishError("Meta API returned an unexpected response")
    return payload


def create_reel_container(config: PublishConfig, video_url: str, caption: str) -> str:
    endpoint = f"{GRAPH_BASE}/{urllib.parse.quote(config.ig_user_id, safe='')}/media"
    result = _request_json(
        endpoint,
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": config.access_token,
        },
    )
    creation_id = str(result.get("id", "")).strip()
    if not creation_id:
        raise MetaPublishError("Meta API did not return a creation id")
    return creation_id


def wait_until_ready(
    config: PublishConfig,
    creation_id: str,
    attempts: int = 30,
    delay: int = 10,
) -> str:
    for _ in range(attempts):
        query = urllib.parse.urlencode(
            {
                "fields": "status_code",
                "access_token": config.access_token,
            }
        )
        result = _request_json(
            f"{GRAPH_BASE}/{urllib.parse.quote(creation_id, safe='')}?{query}"
        )
        status = str(result.get("status_code", "")).upper()
        if status == "FINISHED":
            return status
        if status in TERMINAL_FAILURES:
            raise MetaPublishError(f"Instagram media container ended with status {status}")
        time.sleep(delay)
    raise MetaPublishError("Instagram media container did not finish before timeout")


def publish_container(config: PublishConfig, creation_id: str) -> str:
    endpoint = f"{GRAPH_BASE}/{urllib.parse.quote(config.ig_user_id, safe='')}/media_publish"
    result = _request_json(
        endpoint,
        data={
            "creation_id": creation_id,
            "access_token": config.access_token,
        },
    )
    media_id = str(result.get("id", "")).strip()
    if not media_id:
        raise MetaPublishError("Meta API did not return a published media id")
    return media_id


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Dry-run or publish an approved Instagram Reel through Meta Graph API."
    )
    parser.add_argument("--video-url", required=True, type=_https_url)
    parser.add_argument("--caption", required=True)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Perform the live Meta API write",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if not args.caption.strip():
        print("error: caption cannot be empty", file=sys.stderr)
        return 2

    plan = {
        "platform": "instagram",
        "graph_version": GRAPH_VERSION,
        "media_type": "REELS",
        "video_url": args.video_url,
        "share_to_feed": True,
        "execute": bool(args.execute),
    }

    if not args.execute:
        print(json.dumps(plan, indent=2))
        return 0

    ig_user_id = os.environ.get("META_IG_USER_ID", "").strip()
    access_token = os.environ.get("META_IG_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not access_token:
        print(
            "error: live publishing requires META_IG_USER_ID and META_IG_ACCESS_TOKEN",
            file=sys.stderr,
        )
        return 2

    config = PublishConfig(ig_user_id=ig_user_id, access_token=access_token)
    try:
        creation_id = create_reel_container(config, args.video_url, args.caption)
        wait_until_ready(config, creation_id)
        media_id = publish_container(config, creation_id)
    except MetaPublishError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "platform": "instagram",
                "status": "published",
                "creation_id": creation_id,
                "media_id": media_id,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
