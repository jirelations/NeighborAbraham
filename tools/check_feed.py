#!/usr/bin/env python3
"""Validate the built podcast feed against Apple Podcasts + Podcasting 2.0.

This checks the RENDERED feed.xml (after Jekyll), not the source templates.

Usage:
    python3 tools/check_feed.py _site/feed.xml

Exits 0 when every required field is present and non-empty; exits 1 with a
list of failures otherwise.
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)

NS = {
    "itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd",
    "podcast": "https://podcastindex.org/namespace/1.0",
    "atom": "http://www.w3.org/2005/Atom",
    "content": "http://purl.org/rss/1.0/modules/content/",
}

failures = []
warnings = []


def text(node, path, label):
    value = node.findtext(path, default="", namespaces=NS)
    value = (value or "").strip()
    if not value:
        failures.append(f"missing/empty {label}")
    return value


def attr(node, path, attribute, label):
    el = node.find(path, NS)
    if el is None:
        failures.append(f"missing {label}")
        return ""
    value = (el.get(attribute) or "").strip()
    if not value:
        failures.append(f"empty {label} attribute")
    return value


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("feed")
    args = ap.parse_args()

    tree = ET.parse(args.feed)
    rss = tree.getroot()
    channel = rss.find("channel")
    if channel is None:
        print("FAIL: no <channel>")
        return 1

    # ---- Channel (Apple Podcasts required + Podcasting 2.0) ----
    text(channel, "title", "channel/title")
    text(channel, "link", "channel/link")
    text(channel, "description", "channel/description")
    text(channel, "language", "channel/language")
    text(channel, "copyright", "channel/copyright")
    attr(channel, "atom:link", "href", "channel atom:link rel=self")
    self_link = channel.find("atom:link", NS)
    if self_link is not None and self_link.get("rel") != "self":
        failures.append("channel atom:link is not rel=self")
    text(channel, "itunes:title", "channel/itunes:title")
    text(channel, "itunes:author", "channel/itunes:author")
    text(channel, "itunes:summary", "channel/itunes:summary")
    text(channel, "itunes:owner/itunes:name", "channel/itunes:owner/itunes:name")
    text(channel, "itunes:owner/itunes:email", "channel/itunes:owner/itunes:email")
    attr(channel, "itunes:image", "href", "channel/itunes:image")
    category = channel.find("itunes:category", NS)
    if category is None or not category.get("text"):
        failures.append("missing channel/itunes:category")
    explicit = text(channel, "itunes:explicit", "channel/itunes:explicit")
    if explicit and explicit.lower() not in ("true", "false", "yes", "no"):
        failures.append(f"channel/itunes:explicit not boolean: {explicit!r}")
    text(channel, "itunes:type", "channel/itunes:type")
    channel_guid = text(channel, "podcast:guid", "channel/podcast:guid")
    if channel_guid and not UUID_RE.match(channel_guid):
        failures.append(f"channel/podcast:guid is not a UUID: {channel_guid!r}")
    image = channel.find("image", NS)
    if image is None:
        failures.append("missing channel/image")
    else:
        text(image, "url", "channel/image/url")
        text(image, "title", "channel/image/title")
        text(image, "link", "channel/image/link")

    # ---- Items ----
    items = channel.findall("item")
    if not items:
        warnings.append("feed has ZERO items (expected only before the first episode ships)")
    for i, item in enumerate(items, 1):
        title = text(item, "title", f"item {i}: title")
        link = text(item, "link", f"item {i}: link")
        guid_el = item.find("guid", NS)
        if guid_el is None or not (guid_el.text or "").strip():
            failures.append(f"item {i}: missing/empty guid")
        elif guid_el.get("isPermaLink") != "false":
            failures.append(f"item {i}: guid must be isPermaLink=\"false\"")
        else:
            guid_value = (guid_el.text or "").strip()
            slug = urlsplit(link).path.rstrip("/").split("/")[-1] if link else ""
            expected = f"neighbor-abraham-{slug}" if slug else ""
            if expected and guid_value != expected:
                failures.append(
                    f"item {i}: guid should be {expected!r} (neighbor-abraham-<slug>), got {guid_value!r}"
                )
        pub = text(item, "pubDate", f"item {i}: pubDate")
        if pub:
            try:
                parsedate_to_datetime(pub)
            except (TypeError, ValueError):
                failures.append(f"item {i}: pubDate is not RFC 822: {pub!r}")
        text(item, "description", f"item {i}: description")
        enc = item.find("enclosure", NS)
        if enc is None:
            failures.append(f"item {i}: missing enclosure")
        else:
            url = (enc.get("url") or "").strip()
            length = (enc.get("length") or "").strip()
            mime = (enc.get("type") or "").strip()
            if not url.startswith("https://"):
                failures.append(f"item {i}: enclosure url not https: {url!r}")
            if not length or length == "0":
                failures.append(f"item {i}: enclosure length missing/0")
            if not mime.startswith("audio/"):
                failures.append(f"item {i}: enclosure type not audio/*: {mime!r}")
        duration = text(item, "itunes:duration", f"item {i}: itunes:duration")
        if duration and not (duration.count(":") in (1, 2)):
            failures.append(f"item {i}: itunes:duration not HH:MM[:SS]: {duration!r}")
        text(item, "itunes:episodeType", f"item {i}: itunes:episodeType")
        item_explicit = text(item, "itunes:explicit", f"item {i}: itunes:explicit")
        if item_explicit and item_explicit.lower() not in ("true", "false", "yes", "no"):
            failures.append(f"item {i}: itunes:explicit not boolean")
        text(item, "itunes:season", f"item {i}: itunes:season")
        text(item, "itunes:episode", f"item {i}: itunes:episode")
        item_guid = text(item, "podcast:guid", f"item {i}: podcast:guid")
        if item_guid and not UUID_RE.match(item_guid):
            failures.append(f"item {i}: podcast:guid is not a UUID: {item_guid!r}")
        text(item, "podcast:license", f"item {i}: podcast:license")
        # Podcasting 2.0 person tags: at least one host
        persons = item.findall("podcast:person", NS)
        if not any((p.get("role") or "") == "host" for p in persons):
            failures.append(f"item {i}: no podcast:person role=host")
        # Conditional tags must never be emitted empty
        for tag in ("podcast:transcript", "podcast:chapters"):
            for el in item.findall(tag, NS):
                if not (el.get("url") or "").strip():
                    failures.append(f"item {i}: {tag} emitted with empty url")
        # content:encoded should exist when a description exists
        if item.find("content:encoded", NS) is None:
            warnings.append(f"item {i}: no content:encoded (only description)")

    print(f"channel checks: OK" if not failures else "channel/item checks: FAILURES")
    print(f"items: {len(items)}")
    for w in warnings:
        print(f"WARN {w}")
    for f in failures:
        print(f"FAIL {f}")
    if failures:
        return 1
    print("PASS: all required Apple Podcasts + Podcasting 2.0 fields present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
