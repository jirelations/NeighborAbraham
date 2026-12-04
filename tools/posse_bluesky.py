#!/usr/bin/env python3
"""POSSE: post a just-published episode to BlueSky with a link card, then record the post URL.

Reads one or more episode front matters (--slug), posts one app.bsky.feed.post
per episode with an app.bsky.embed.external link card (thumb = the episode's
Archive.org artwork), and appends the bsky.app post URL to that episode's
`syndication:` list.

Idempotent: an episode whose syndication: already contains a BlueSky URL
(bsky.app/profile/ or at://) is skipped, so re-running the Action never
double-posts.

Python standard library only. The app password is a repo secret, never committed.

Usage:
  python3 tools/posse_bluesky.py \
      --handle neighborabraham.bsky.social \
      --app-password "$BS_APP_PASSWORD" \
      --site-url https://nathangibson.github.io/neighbor-abraham \
      --episodes-dir _episodes \
      --slug s01-e03-child-development-nigeria \
      [--slug s01-e00-trailer] \
      [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

PDS = "https://bsky.social"
IMAGE_LIMIT = 1_000_000  # BlueSky uploadBlob + our spec: image <= ~1 MB


def http_json(url: str, payload: dict, token: str | None = None) -> dict:
    req = urllib.request.Request(url, data=json.dumps(payload).encode())
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def http_upload(url: str, data: bytes, content_type: str, token: str) -> dict:
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", content_type)
    req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def create_session(handle: str, app_password: str) -> dict:
    return http_json(
        f"{PDS}/xrpc/com.atproto.server.createSession",
        {"identifier": handle, "password": app_password},
    )


def fetch_artwork(url: str) -> tuple[bytes, str] | None:
    """Download the episode artwork for the link-card thumb.

    Returns (bytes, mime_type) or None when the URL is unusable (missing,
    not an image, or larger than IMAGE_LIMIT) so the caller can fall back to a
    text-only post instead of failing the whole publish.
    """
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "neighbor-abraham-posse/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            ctype = resp.headers.get("Content-Type", "")
    except Exception as exc:  # network errors must not block the announcement
        print(f"WARN: artwork fetch failed ({url}): {exc}", file=sys.stderr)
        return None
    if not ctype.startswith("image/") or len(data) > IMAGE_LIMIT:
        print(f"WARN: artwork unusable ({url}, {len(data)} bytes, {ctype}) — text-only post",
              file=sys.stderr)
        return None
    return data, ctype


def read_front_matter(path: str) -> dict:
    text = open(path, encoding="utf-8").read()
    fm = text.split("---", 2)
    if len(fm) < 3:
        return {}
    out: dict[str, str] = {}
    for line in fm[1].splitlines():
        m = line.split(":", 1)
        if len(m) == 2 and not line.startswith(" ") and not line.startswith("\t"):
            out[m[0].strip()] = m[1].strip().strip('"\'')
    return out


def syndicated(path: str) -> bool:
    text = open(path, encoding="utf-8").read()
    return ("bsky.app/profile/" in text) or ("  - at://" in text)


def plan_post(episodes_dir: str, slug: str, site_url: str) -> tuple[dict, str] | None:
    """Return (front_matter, file_path) for a slug, or None if nothing to do."""
    path = os.path.join(episodes_dir, f"{slug}.md")
    if not os.path.exists(path):
        print(f"WARN: no _episodes file for slug {slug}", file=sys.stderr)
        return None
    if syndicated(path):
        print(f"SKIP  {slug}: already syndicated on BlueSky")
        return None
    fm = read_front_matter(path)
    if not fm.get("title") or not fm.get("date"):
        print(f"WARN: {slug} missing title/date front matter", file=sys.stderr)
        return None
    return fm, path


def build_text(fm: dict, slug: str, site_url: str) -> str:
    try:
        d = datetime.strptime(fm["date"][:10], "%Y-%m-%d")
        date_label = d.strftime("%B %d, %Y")
    except ValueError:
        date_label = fm["date"][:10]
    page = f"{site_url.rstrip('/')}/{slug}/"
    return (
        f"New episode: {fm['title']}\n\n"
        f"Neighbor Abraham — {date_label}\n"
        f"Audio, transcript and full credits, CC BY 4.0: {page}"
    )


def build_embed(fm: dict, site_url: str, slug: str, session: dict, dry_run: bool):
    """Return the embed dict (link card) or None for a text-only post."""
    page = f"{site_url.rstrip('/')}/{slug}/"
    title = fm["title"][:300]
    desc = (fm.get("subtitle") or fm.get("summary") or fm.get("description") or "")[:200]
    desc = " ".join(desc.split())
    external = {"uri": page, "title": title}
    if desc:
        external["description"] = desc
    thumb = None
    if not dry_run and fm.get("artwork"):
        art = fetch_artwork(fm["artwork"])
        if art:
            data, ctype = art
            try:
                blob = http_upload(
                    f"{PDS}/xrpc/com.atproto.repo.uploadBlob", data, ctype, session["accessJwt"]
                )["blob"]
                external["thumb"] = blob
            except Exception as exc:
                print(f"WARN: thumbnail upload failed — text-only post: {exc}", file=sys.stderr)
    if not dry_run and "thumb" not in external:
        return None  # never send a card whose image failed; text-only is fine
    return {"$type": "app.bsky.embed.external", "external": external}


def create_post(handle: str, app_password: str, fm: dict, slug: str,
                site_url: str, dry_run: bool) -> str:
    """Post one episode; returns the bsky.app post URL (or a placeholder in dry-run)."""
    text = build_text(fm, slug, site_url)
    if dry_run:
        print(f"PLAN  {slug}: {text.splitlines()[0]}")
        return "<dry-run: no post made>"

    session = create_session(handle, app_password)
    did = session["did"]
    embed = build_embed(fm, site_url, slug, session, dry_run=False)
    record: dict = {
        "$type": "app.bsky.feed.post",
        "text": text,
        "createdAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    if embed:
        record["embed"] = embed
    rec = http_json(
        f"{PDS}/xrpc/com.atproto.repo.createRecord",
        {"repo": did, "collection": "app.bsky.feed.post", "record": record},
        token=session["accessJwt"],
    )
    uri = rec.get("uri", "")
    rkey = uri.rsplit("/", 1)[-1]
    post_url = f"https://bsky.app/profile/{did}/post/{rkey}"
    print(f"POST  {slug}: {post_url}")
    return post_url


def append_syndication(episodes_dir: str, slug: str, post_url: str) -> None:
    path = os.path.join(episodes_dir, f"{slug}.md")
    text = open(path, encoding="utf-8").read()
    line = f"  - {post_url}   # BlueSky post"

    def replace(re_start: int, re_end: int, new_block: str) -> None:
        fixed = text[:re_start] + new_block + text[re_end:]
        open(path, "w", encoding="utf-8").write(fixed)
        print(f"syndication recorded in {os.path.basename(path)}")

    m_empty = re.search(r"^syndication:\s*\[\s*\]\s*$", text, re.M)
    if m_empty:
        replace(m_empty.start(), m_empty.end(), f"syndication:\n{line}")
        return
    m_key = re.search(r"^syndication:\s*$", text, re.M)
    if m_key:
        after = m_key.end()
        m_block = re.search(r"\n(?:[ \t]+-[^\n]*\n)+", text[after:])
        insert_at = after + (m_block.end() - 1 if m_block else 0)
        replace(insert_at, insert_at, "\n" + line)
        return
    m_close = closing_fence(text)
    if m_close is not None:
        replace(m_close, m_close, f"syndication:\n{line}\n")
        return
    print(f"WARN: no front matter in {slug}.md; post URL not recorded", file=sys.stderr)


def closing_fence(text: str) -> int | None:
    """Start position of the front-matter closing `---` fence.

    Files start with the opening fence, so the closing fence is the SECOND line
    that is exactly `---`. A bare `---` later in the body (markdown rule) must
    not be mistaken for the fence.
    """
    fences = [m.start() for m in re.finditer(r"^---\s*$", text, re.M)]
    if text.startswith("---"):
        return fences[1] if len(fences) >= 2 else None
    return fences[0] if fences else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--handle", required=True)
    ap.add_argument("--app-password", required=True)
    ap.add_argument("--site-url", required=True)
    ap.add_argument("--episodes-dir", default="_episodes")
    ap.add_argument("--slug", action="append", required=True,
                    help="episode slug to post; repeat for multiple episodes")
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would be posted; make no network calls")
    args = ap.parse_args()

    posted = 0
    for slug in args.slug:
        plan = plan_post(args.episodes_dir, slug, args.site_url)
        if plan is None:
            continue
        fm, path = plan
        post_url = create_post(args.handle, args.app_password, fm, slug,
                               args.site_url, args.dry_run)
        if not args.dry_run and post_url.startswith("http"):
            append_syndication(args.episodes_dir, slug, post_url)
            posted += 1
    print(f"Done. {posted} episode{'s' if posted != 1 else ''} posted to BlueSky.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
