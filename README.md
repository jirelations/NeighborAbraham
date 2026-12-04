# Neighbor Abraham — website, feed, and POSSE

The canonical record of every episode: page, transcript, chapters, license.
Everything else (RSS, Archive.org, social) points at this repo.

**Show:** We help you break the taboo of asking your neighbor about their religion.
**Charter:** Non-commercial, open access, CC BY 4.0.

- Live site (staging): https://jirelations.github.io/NeighborAbraham/ — canonical domain neighborabraham.com not set up yet
- RSS feed: https://jirelations.github.io/NeighborAbraham/feed.xml
- Audio: hosted on the Internet Archive (never committed to this repo)

## Repo layout

```
nathangibson/neighbor-abraham        GitHub Pages, branch: main
  _config.yml                        site metadata; episodes collection
  _data/channel.yml                  channel-level RSS fields (set once)
  _episodes/<slug>.md                one page per episode (front matter = feed source)
  _layouts/                          default, index, episode
  _includes/                         player, chapters, transcript, licence, footer
  feed.xml                           the podcast RSS (Liquid template, built by Jekyll)
  assets/art/                        cover art (3000×3000, sRGB, ≤500 kB)
  assets/css/site.css
  about.md  license.md  index.md
  ADD-EPISODE.md                     adding an episode in 8 steps
  SETUP.md                           one-time setup for Nathan
  tools/posse_bluesky.py             posts newest episode to BlueSky + records URL
  tools/episode_meta.py              metadata.yml → front matter/feed item (other card)
  .github/workflows/validate.yml     build + feed validation, fails the merge
  .github/workflows/posse.yml        BlueSky post on merge
```

## How an episode reaches the feed

Episode pages live in `_episodes/`. Their front matter is generated from the
episode's `metadata.yml` (single source of truth). `feed.xml` is a Liquid
template that reads every `_episodes/*.md` through the `episodes` collection and
emits the podcast-namespace RSS. GitHub Pages builds the site (including the
feed) on every push; the `validate` Action checks the result and blocks a broken
feed; the `posse` Action posts the newest episode to BlueSky on merge.

## Docs

- [Add an episode](ADD-EPISODE.md) — 8 steps, copy-previous-page style.
- [One-time setup](SETUP.md) — repo, Pages, secrets, artwork, contact email.
- [Subscribe](https://nathangibson.github.io/neighbor-abraham/feed.xml)

## License

CC BY 4.0. See [license.md](license.md).
