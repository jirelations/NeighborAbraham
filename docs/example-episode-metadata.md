# Complete episode metadata — field-by-field

Two files work together:

- `examples/s01-e01-example-complete-metadata.md` — a ready-to-copy episode page
  with **every field filled in** (fictional values).
- `docs/example-episode-feed.xml` — the exact `<item>` the feed emits for it,
  generated from a real Jekyll build.

`examples/` is excluded from the build, so the example never appears on the site
or in `feed.xml`.

## How to use it

```bash
cp examples/s01-e01-example-complete-metadata.md _episodes/s01-e01-<topic>.md
# edit every value, rename slug/guid, then:
python3 tools/mint_podcast_guid.py _episodes/s01-e01-<topic>.md
bundle exec jekyll build
python3 tools/check_feed.py _site/feed.xml
```

## Fields that reach the RSS item

| Front matter | Required | Emitted as | Notes |
|---|---|---|---|
| `title` | yes | `<title>`, `<itunes:title>` | Episode title, no season prefix |
| `subtitle` | yes | `<itunes:subtitle>` | ≤ 100 characters |
| `summary` | yes | `<description>`, `<itunes:summary>` | 1–2 sentences; falls back to `subtitle` |
| `description` | recommended | `<content:encoded>` (CDATA) | Markdown, 150–400 words; show notes in apps |
| `date` | yes | `<pubDate>` | `YYYY-MM-DD`; converted to RFC 822 |
| `season` | yes | `<itunes:season>`, `<podcast:season>` | Integer |
| `episode` | yes | `<itunes:episode>`, `<podcast:episode>` | Integer within the season |
| `episode_type` | recommended | `<itunes:episodeType>` | `full` (default), `trailer`, `bonus` |
| `explicit` | yes | `<itunes:explicit>` | `true` / `false` |
| `duration` | yes | `<itunes:duration>` | **`HH:MM:SS`** (Apple format). Page shows derived minutes |
| `audio_url` | yes | `<enclosure url>` | HTTPS Archive.org direct download |
| `audio_bytes` | yes | `<enclosure length>` | Exact byte size; **never 0** |
| `audio_mime` | yes | `<enclosure type>` | `audio/mpeg` for MP3 |
| `artwork` | yes | `<itunes:image href>` | 3000×3000 sRGB JPEG ≤ 500 kB |
| `guid` | yes | `<guid isPermaLink="false">` | Must be `neighbor-abraham-<slug>`; **never change** |
| `podcast_guid` | yes | `<podcast:guid>` | UUID, minted once by `tools/mint_podcast_guid.py` |
| `transcript_url` | optional | `<podcast:transcript type="text/vtt">` | Omitted entirely when empty |
| `chapters_url` | optional | `<podcast:chapters type="application/json">` | URL of the chapters **JSON**, not the page list; omitted when empty |
| `guest_name` | optional | `<podcast:person role="guest">` | Hosts come from `_data/channel.yml`, not per episode |
| `slug` | yes | page URL; guid fallback | `sNN-eNN-<short-topic>`, also the permalink |

Everything else in the item (`<link>`, `<author>`, `<itunes:author>`,
`<podcast:license>`, host `podcast:person` tags) comes from
`_data/channel.yml` — set once, not per episode.

## Fields used by the episode page (not by RSS)

| Front matter | Appears as |
|---|---|
| `layout` | `episode`; normally supplied by `_config.yml` defaults |
| `image` | Open Graph / Twitter card image |
| `what_this_is` | "What this episode is about" paragraph |
| `in_this_episode` | "In this episode" bullet list |
| `guest` | Guest line, e.g. "Name, role" |
| `guest_bio` | Guest biography paragraph |
| `chapters` | On-page chapter list (`start`, `title`, optional `link`) |
| `transcript_inline` | Inline transcript block |
| `credits.hosts` / `.producer` / `.editor` / `.music` | Credits definition list |
| `license` | Triggers the credits/licence section |
| `license_line` | Overrides the default CC BY 4.0 line |

## Fields kept for the wider pipeline (not emitted per item today)

`language`, `keywords`, `syndication`, `consent` — used by the metadata
toolchain/CI and future namespaces; harmless to include, but they do not change
the current feed item.

## Traps this example is designed to catch

- **`guid` must equal `neighbor-abraham-<slug>`.** A Liquid filter bug used to
  append the slug to an existing `guid`, producing
  `neighbor-abraham-<slug><slug>`; `tools/check_feed.py` now fails any item whose
  guid does not match its link slug.
- **`chapters` ≠ `chapters_url`.** The list renders on the page; the feed tag
  needs the published JSON URL.
- **`duration` is not "38 min".** `HH:MM:SS` only; `check_feed.py` rejects other
  shapes.
- **Empty optional tags are not allowed**: no `transcript_url`/`chapters_url`
  means no tag at all, never `url=""`.
- **`podcast_guid` is minted once.** Changing it breaks episode identity in
  Podcasting 2.0 clients.

## Channel-level fields (set once in `_data/channel.yml`)

`title`, `podcast_guid`, `link`, `hosts`, `description`, `language`,
`itunes_author`, `itunes_owner.name/email`, `itunes_image.href`,
`itunes_category`, `itunes_explicit`, `itunes_type`, `copyright`,
`creativecommons_license`.
