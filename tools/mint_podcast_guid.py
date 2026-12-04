#!/usr/bin/env python3
"""Mint stable Podcasting 2.0 GUIDs for episode front matter.

Podcasting 2.0 wants <podcast:guid> to be a UUID. Jekyll cannot generate one at
build time (GitHub Pages forbids custom plugins), so each episode stores its
UUID in front matter as `podcast_guid:`.

Usage:
    python3 tools/mint_podcast_guid.py            # mint for all _episodes/*.md
    python3 tools/mint_podcast_guid.py --check    # validate only (CI)
    python3 tools/mint_podcast_guid.py file1.md … # mint/check specific files

The minted UUID is written once and then never changes — it is the episode's
identity in Podcasting 2.0 clients, just like <guid> is in RSS.
"""
import argparse
import glob
import re
import sys
import uuid

FIELD_RE = re.compile(r"^podcast_guid:\s*[\"']?([0-9a-f-]{36})[\"']?\s*$", re.I | re.M)
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)


def split_front_matter(text):
    if not text.startswith("---\n"):
        return None, None
    end = text.find("\n---", 3)
    if end == -1:
        return None, None
    return text[4:end + 1], text[end + 4:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--check", action="store_true", help="validate, do not write")
    args = ap.parse_args()

    files = args.files or sorted(glob.glob("_episodes/*.md"))
    failures, seen = [], {}
    for path in files:
        text = open(path, encoding="utf-8").read()
        fm, rest = split_front_matter(text)
        if fm is None:
            failures.append(f"{path}: no front matter")
            continue
        assert rest is not None
        match = FIELD_RE.search(fm)
        if match:
            value = match.group(1).lower()
            if not UUID_RE.match(value):
                failures.append(f"{path}: podcast_guid is not a UUID: {value!r}")
            elif value in seen:
                failures.append(f"{path}: duplicate podcast_guid also used by {seen[value]}")
            else:
                seen[value] = path
            continue
        if args.check:
            failures.append(f"{path}: missing podcast_guid")
            continue
        value = str(uuid.uuid4())
        seen[value] = path
        if re.search(r"^guid:.*$", fm, re.M):
            fm = re.sub(r"^(guid:.*)$", rf"\1\npodcast_guid: {value}", fm, count=1, flags=re.M)
        else:
            fm = fm.rstrip("\n") + f"\npodcast_guid: {value}\n"
        open(path, "w", encoding="utf-8").write("---\n" + fm + "---" + rest)
        print(f"minted {value}  {path}")

    if failures:
        for f in failures:
            print(f"FAIL {f}")
        return 1
    print(f"OK: {len(seen)} episode(s) carry a unique podcast_guid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
