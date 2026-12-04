# Feed generator — decision and rationale

## Decision

`feed.xml` is a **Jekyll Liquid template at the repo root** that GitHub Pages
builds on every push. The `validate` Action checks the *built* `_site/feed.xml`
and fails the merge if it is invalid. Nothing generated is committed.

## Why not a custom Jekyll plugin?

GitHub Pages executes only a fixed, whitelisted set of Jekyll plugins
(`jekyll-seo-tag`, `jekyll-feed`, `jekyll-sitemap`, …). **Custom `_plugins/*.rb`
Ruby plugins are not run on Pages.** A plugin would only work with local builds
or a non-Pages host, which contradicts the goal of a zero-ops Pages site.

## Why not the `jekyll-feed` plugin?

`jekyll-feed` is whitelisted and would generate a valid Atom/RSS feed, but it
**cannot emit the podcast-namespace tags** this show needs per
`episode-metadata-spec.md`: `<podcast:transcript>`, `<podcast:chapters>`,
`<podcast:license>`, `<podcast:person>`, `<podcast:season>/<podcast:episode>`,
and `<itunes:*>` fields. Those require exact control of the output, which a
template gives us.

## Why the template + validation-in-CI approach

- **One source of truth:** the feed is derived from `_episodes/*.md` front
  matter at build time, so it can never drift from the pages.
- **Works on Pages with no extra hosting:** a `.xml` file with Liquid is an
  ordinary Jekyll page.
- **Fail loudly:** the `validate` workflow runs `xmllint` against the built feed
  and greps for required namespace tags; a red build blocks the merge, which is
  the "green build means publishable" contract.
- **No committed artifact:** nothing needs to be regenerated and re-committed;
  Pages rebuilds the feed automatically.

## Where the feed fields come from

- **Channel-level** (`<title>`, `<itunes:author>`, `<itunes:owner>`,
  `<itunes:image>`, category, copyright, license): `_data/channel.yml`.
- **Item-level** (title, guid, pubDate, enclosure, transcript, chapters,
  duration, episodeType, season/episode): the episode's own front matter,
  generated from `metadata.yml`.

## Front-matter fields the feed template requires per episode

`slug`, `guid`, `title`, `subtitle`, `summary`, `date`, `duration`, `explicit`,
`season`, `episode`, `episode_type`, `audio_url`, `audio_bytes`, `audio_mime`,
`artwork`, `transcript_url`, `chapters_url`, `guest_name`. These are produced by
`tools/episode_meta.py` from `metadata.yml`; the `validate` Action's front-matter
check enforces they are present.
