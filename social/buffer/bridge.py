#!/usr/bin/env python3
"""Connect existing Buffer Instagram + Facebook channels to one original Reel.

Dry-run by default. --execute schedules only verified NOSTALGIA.EXE channels.
Uses Buffer's official GraphQL API and direct tus upload, avoiding Meta tokens,
external media hosting, and third-party posting fees.
"""
from __future__ import annotations
import argparse
import base64
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.buffer.com"
UPLOAD = "https://uploads.buffer.com/uploads"
ALLOWED = {
    "instagram": ("instagram.com", "nostalgia.exe.in"),
    "facebook": ("facebook.com", "nostalgiaexe"),
}


class BufferError(RuntimeError):
    pass


def key():
    return (os.environ.get("BUFFER_API_KEY") or "").strip()


def request_json(url, payload, *, token, headers=None):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {"api.buffer.com", "uploads.buffer.com"} or parsed.username or parsed.password:
        raise BufferError("Untrusted Buffer destination")
    custom = {"Authorization": "Bearer " + token}
    if headers:
        custom.update(headers)
    req = urllib.request.Request(url, data=payload, headers=custom, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as response:  # nosec B310
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not print provider bodies: a service may echo a request/token.
        raise BufferError("Buffer returned HTTP " + str(exc.code)) from None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise BufferError("Buffer request failed: " + type(exc).__name__) from None
    if not isinstance(result, dict):
        raise BufferError("Unexpected response shape from Buffer")
    return result


def graphql(query, variables=None, *, token=None):
    token = token or key()
    if not token:
        raise BufferError("BUFFER_API_KEY GitHub Actions secret is not configured")
    result = request_json(
        API,
        json.dumps({"query": query, "variables": variables or {}}).encode("utf-8"),
        token=token,
        headers={"Content-Type": "application/json", "User-Agent": "NostalgiaExeBridge/1.0"},
    )
    if result.get("errors"):
        raise BufferError("Buffer GraphQL request failed. Check key scopes and API schema.")
    return result.get("data") or {}


def discover():
    organizations = graphql(
        "query { account { organizations { id name } } }"
    ).get("account", {}).get("organizations", [])
    discovered = []
    for org in organizations:
        oid = str(org.get("id", ""))
        if not re.fullmatch(r"[A-Za-z0-9_-]{3,100}", oid):
            continue
        data = graphql(
            "query { channels(input:{organizationId:" + json.dumps(oid) + "}) {"
            " id name service type externalLink isDisconnected isLocked isQueuePaused } }"
        )
        for channel in data.get("channels") or []:
            channel["organizationId"] = oid
            discovered.append(channel)
    return discovered


def url_matches(channel, service):
    raw = str(channel.get("externalLink") or "").strip()
    if not raw:
        return False
    parsed = urllib.parse.urlsplit(raw)
    host = (parsed.hostname or "").lower().removeprefix("www.")
    expected_host, expected_slug = ALLOWED[service]
    slug = parsed.path.strip("/").lower()
    return (
        host in (expected_host, "m." + expected_host)
        and slug == expected_slug
    )


def match_channels(channels):
    chosen = {}
    for service in ALLOWED:
        exact = (os.environ.get("BUFFER_" + service.upper() + "_CHANNEL_ID") or "").strip()
        matches = [
            c for c in channels
            if str(c.get("service", "")).lower() == service
            and (str(c.get("id")) == exact if exact else url_matches(c, service))
        ]
        if len(matches) != 1:
            # Never post to a profile solely because it contains "nostalgia".
            raise BufferError(
                f"{service}: expected exactly one verified NOSTALGIA.EXE Buffer channel; "
                f"found {len(matches)}. Provide an exact channel ID if Buffer hides its URL."
            )
        channel = matches[0]
        if channel.get("isDisconnected") or channel.get("isLocked") or channel.get("isQueuePaused"):
            raise BufferError(service + ": Buffer channel is disconnected, locked, or queue-paused")
        account_type = str(channel.get("type") or "").lower()
        if service == "facebook" and account_type != "page":
            raise BufferError("Facebook target is not a Page")
        if service == "instagram" and account_type == "profile":
            raise BufferError("Instagram personal profiles require manual notification posting")
        chosen[service] = channel
    return chosen


def find_existing(organization_id, channel_id, caption):
    # Search recent scheduled/sent/draft posts and refuse duplicate identical captions.
    query = (
        "query { posts(first:100,input:{organizationId:" + json.dumps(organization_id)
        + ",filter:{channelIds:[" + json.dumps(channel_id)
        + "],status:[draft,scheduled,sending,sent,needs_approval]}}) { edges { node { id text } } } }"
    )
    posts = graphql(query).get("posts", {}).get("edges", [])
    return next((str(x["node"]["id"]) for x in posts
                 if x.get("node", {}).get("text") == caption), None)


def upload_file(path, organization_id):
    path = Path(path)
    if not path.is_file() or path.suffix.lower() != ".mp4":
        raise BufferError("Expected a local .mp4 rendered by our Reel workflow")
    size = path.stat().st_size
    if not 1000 <= size <= 100 * 1024 * 1024:
        raise BufferError("Video is empty or larger than Buffer's one-request upload limit")
    meta = ",".join(
        f"{name} {base64.b64encode(value.encode()).decode()}"
        for name, value in (("filename", path.name), ("organizationId", organization_id))
    )
    response = request_json(
        UPLOAD, path.read_bytes(), token=key(),
        headers={
            "Tus-Resumable": "1.0.0",
            "Content-Type": "application/offset+octet-stream",
            "Upload-Length": str(size),
            "Upload-Metadata": meta,
        }
    )
    if response.get("type") != "video" or response.get("status") != "ready":
        raise BufferError("Uploaded video asset was not ready")
    asset_id = str(response.get("id") or "")
    if not asset_id:
        raise BufferError("Buffer upload did not return a video asset id")
    return asset_id


def create_queued_post(channel, service, asset_id, caption, title):
    metadata = (
        {"instagram": {"type": "reel", "shouldShareToFeed": True}}
        if service == "instagram"
        else {"facebook": {"type": "reel", "title": title[:80]}}
    )
    input_value = {
        "channelId": channel["id"],
        "text": caption,
        "mode": "addToQueue",
        "schedulingType": "automatic",
        "assets": [{"video": {"id": asset_id}}],
        "metadata": metadata,
        "aiAssisted": True,  # Original caption and storyboard are AI-assisted; assets are procedurally rendered.
    }
    result = graphql(
        "mutation CreatePost($input:CreatePostInput!){"
        "createPost(input:$input){__typename ... on PostActionSuccess {post{id dueAt}}"
        " ... on MutationError {message}}}",
        {"input": input_value}
    ).get("createPost") or {}
    post = result.get("post") or {}
    if not post.get("id"):
        raise BufferError(service + ": Buffer rejected post creation; see provider's API permissions and content restrictions")
    return {"platform": service, "status": "queued", "post_id": post["id"], "due_at": post.get("dueAt")}


def run(args):
    if not key():
        print(json.dumps({"buffer": "not_connected", "reason": "BUFFER_API_KEY is not configured in GitHub Actions"}))
        return 2 if args.execute else 0
    chosen = match_channels(discover())
    print(json.dumps({
        "buffer": "connected",
        "instagram": "verified",
        "facebook": "verified",
        "execute": bool(args.execute),
    }))
    if not args.video and not args.caption and not args.execute:
        return 0
    if not (args.video and args.caption and args.caption.strip()):
        raise BufferError("Video file and nonempty caption are required to queue a Reel")
    if not args.execute:
        print("DRY RUN: Both destination pages verified. No media uploaded or posts queued.")
        return 0
    results = []
    assets = {}
    for service in ("instagram", "facebook"):
        channel = chosen[service]
        existing = find_existing(channel["organizationId"], channel["id"], args.caption)
        if existing:
            results.append({"platform": service, "status": "already_in_buffer", "post_id": existing})
            continue
        org = channel["organizationId"]
        if org not in assets:
            assets[org] = upload_file(args.video, org)
        results.append(create_queued_post(
            channel, service, assets[org], args.caption, args.title or "NOSTALGIA.EXE"
        ))
    print(json.dumps({"buffer_receipts": results}, indent=2))
    return 0


def main():
    p = argparse.ArgumentParser(description="Buffer NOSTALGIA.EXE FB+IG Reel bridge")
    p.add_argument("--video", help="Path to an original MP4")
    p.add_argument("--caption", help="Unique episode caption")
    p.add_argument("--title", default="NOSTALGIA.EXE")
    p.add_argument("--execute", action="store_true", help="Queue to both Buffer channels, never publish-now")
    args = p.parse_args()
    try:
        return run(args)
    except BufferError as exc:
        print("BUFFER BRIDGE: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
