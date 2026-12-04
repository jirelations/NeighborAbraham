---
# ============================================================================
# EXAMPLE EPISODE — every field the site and the RSS feed can consume.
# Copy this file to _episodes/<slug>.md, replace every EXAMPLE value, then run
#   python3 tools/mint_podcast_guid.py _episodes/<slug>.md
# Do NOT ship this file as an episode: its audio/transcript URLs are fictional.
# ============================================================================

layout: episode                     # set by _config.yml defaults; explicit for clarity

# --- Identity ---------------------------------------------------------------
slug: s01-e01-example-episode       # sNN-eNN-<short-topic>; also the page URL
title: "Example: talking across the fence"
subtitle: "A fictional episode used to show every field the feed needs (max 100 chars)."
summary: "Fictional demonstration episode: it fills every RSS and page field so a real episode can be copied from it."   # 1–2 sentences; feed <description> + itunes:summary
description: |                      # markdown; becomes <content:encoded> (show notes in podcast apps)
  ## What happens

  This is **example text** for a fictional episode. It demonstrates the show-notes
  block that podcast apps render from `content:encoded`: a short scene, who speaks,
  and what the listener takes away.

  - A concrete moment from the conversation
  - The everyday problem the guest was solving
  - What changed afterwards

  Replace this with 150–400 words for a real episode.

date: 2026-12-04                   # publication date; becomes <pubDate> (RFC 822)
season: 1                          # <itunes:season> + <podcast:season>
episode: 1                         # <itunes:episode> + <podcast:episode>
episode_type: full                 # full | trailer | bonus → <itunes:episodeType>
duration: "00:38:12"               # HH:MM:SS (Apple format) → <itunes:duration>; page shows "38 min"
explicit: false                    # true/false → <itunes:explicit>

# --- Audio enclosure (Internet Archive) -------------------------------------
audio_url: "https://archive.org/download/neighbor-abraham-example/s01-e01-example-episode.mp3"
audio_bytes: 36700160              # exact byte size → enclosure length
audio_mime: "audio/mpeg"           # enclosure type (audio/mpeg for MP3)

# --- Artwork ----------------------------------------------------------------
artwork: "https://archive.org/download/neighbor-abraham-example/cover-3000.jpg"   # 3000×3000 sRGB JPEG ≤500 kB → <itunes:image>
image: "https://archive.org/download/neighbor-abraham-example/cover-3000.jpg"     # Open Graph/Twitter card image

# --- Stable identifiers (never change after publication) ---------------------
guid: "neighbor-abraham-s01-e01-example-episode"   # RSS <guid isPermaLink="false">
podcast_guid: "00000000-0000-4000-8000-000000000001"  # UUID; Podcasting 2.0 <podcast:guid> (mint a real one)

# --- Transcript and chapters (optional but recommended) ---------------------
transcript_url: "https://archive.org/download/neighbor-abraham-example/s01-e01-example-episode.vtt"
chapters_url: "https://archive.org/download/neighbor-abraham-example/s01-e01-example-episode-chapters.json"
transcript_inline: |               # optional accessible transcript shown on the page
  [00:00:00] Nathan: This is example transcript text for the demonstration episode.

# --- People -----------------------------------------------------------------
guest_name: "Example Guest"        # <podcast:person role="guest">; hosts come from _data/channel.yml
guest: "Example Guest, child-development worker (fictional example)."
guest_bio: "A fictional biography used only to show where the guest bio appears on the episode page."

# --- Page-only structure ----------------------------------------------------
what_this_is: "A fictional episode that exists to document every metadata field. Replace this paragraph with two or three sentences on what the listener will hear."
in_this_episode:
  - "How the example field set maps to RSS tags"
  - "Where each value appears on the episode page"
  - "Which fields must never change after publication"
chapters:                          # on-page chapter list; the feed uses chapters_url (JSON) separately
  - {start: "00:00:00", title: "Cold open"}
  - {start: "00:01:10", title: "Who the guest is"}
  - {start: "00:08:45", title: "The everyday problem"}
  - {start: "00:31:20", title: "What changed"}

# --- Credits and licence ----------------------------------------------------
credits:
  hosts: ["Nathan P. Gibson", "Marie"]
  producer: "Example Producer"
  editor: "Example Editor"
  music: "Example theme music, CC BY 4.0"
license: "CC-BY-4.0"
license_line: "© 2026 Nathan P. Gibson and contributors. Licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)."

# --- Administrative fields (not emitted in RSS by the current templates) ----
language: en                       # kept for metadata.yml / future podcast:language
keywords: [example, metadata, documentation]
syndication: []                    # filled by CI after publication
consent: {recorded: true, file: "consent/example-consent.pdf"}
---

<!-- The episode layout renders fields, not this body. Keep notes here if useful. -->
