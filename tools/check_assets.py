#!/usr/bin/env python3
"""Fail the build if any local asset referenced by a rendered page is missing.

Catches the class of bug where a stylesheet/webfont is referenced in HTML but
never made it into _site (e.g. an over-broad .gitignore rule), which shows up
in production as unstyled pages and missing icons.

Usage:
    python3 tools/check_assets.py _site [--baseurl /NeighborAbraham]
"""
import argparse
import os
import sys
from urllib.parse import unquote, urlsplit

import re

HTML_RE = re.compile(r'(?:src|href)\s*=\s*["\']([^"\']+)["\']', re.I)


def resolve(ref, root, baseurl):
    parts = urlsplit(ref)
    if parts.scheme in ("http", "https", "mailto", "data", "javascript"):
        return None
    if not parts.path or parts.path.startswith("#"):
        return None
    path = unquote(parts.path)
    if baseurl and (path == baseurl or path.startswith(baseurl + "/")):
        path = path[len(baseurl):]
    if path.startswith("/"):
        path = path.lstrip("/")
    target = os.path.normpath(os.path.join(root, path))
    # Directory URLs are served as index.html.
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target


def default_baseurl():
    try:
        with open("_config.yml", encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"^baseurl:\s*[\"']?([^\"'\s#]+)", line)
                if m:
                    return m.group(1)
    except OSError:
        pass
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default="_site")
    ap.add_argument("--baseurl", default=None)
    args = ap.parse_args()
    base = args.baseurl if args.baseurl is not None else default_baseurl()
    baseurl = "/" + base.strip("/") if base.strip("/") else ""

    missing, checked = [], 0
    for dirpath, _dirs, files in os.walk(args.root):
        for name in files:
            if not name.endswith(".html"):
                continue
            full = os.path.join(dirpath, name)
            text = open(full, encoding="utf-8", errors="ignore").read()
            for ref in HTML_RE.findall(text):
                target = resolve(ref, args.root, baseurl)
                if not target:
                    continue
                checked += 1
                if not os.path.isfile(target):
                    missing.append(f"{os.path.relpath(full, args.root)} -> {ref}")
    print(f"checked {checked} local asset reference(s)")
    if missing:
        print(f"MISSING {len(missing)} asset(s):")
        for m in missing[:25]:
            print("  " + m)
        return 1
    print("PASS: every local asset reference resolves inside _site")
    return 0


if __name__ == "__main__":
    sys.exit(main())
