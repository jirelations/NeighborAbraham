# Jekyll render — Layout A implementation (2026-12-04)

Screenshots of the **Jekyll build** (not the static mockup in `../mockup/`) used
to verify the homepage design after implementation. The design follows
`../layout-sketches/layout-A-hero-overlay.svg` and the approved mockup.

| File | What it shows |
|---|---|
| `home-desktop.png` | Homepage, hero → floating latest-episode card → subscribe pills, 1200 px |
| `home-seasons.png` | Season blocks with large headers on coloured backgrounds + episode grids |
| `home-seasons-mobile.png` | Season block at 390 px |
| `episode-page.png` | Episode page: navbar, cover + title header, native player |
| `about-page.png` | About page re-skinned in the same chrome |

`home-empty-state.png` is the **real build with zero episodes** (current state
of the site): the floating card is replaced by a "Season 1 is in production"
note, and the hero play button is omitted because there is no audio yet.
Season blocks are data-driven from `_data/seasons.yml`; Season 1 is
"When talk saves lives" (`tone: blue`). The orange block in the screenshot is
a fixture-only Season 2 used to prove grouping and alternating colours.

## How these were produced

```bash
export PATH="$HOME/.rbenv/versions/3.3.1/bin:$PATH"
JEKYLL_NO_BUNDLER_REQUIRE=true jekyll build --baseurl "" --destination /tmp/na-site
python3 -m http.server 8796 --directory /tmp/na-site
```

The card/grid screenshots come from a throwaway fixture with six sample
`_episodes/*.md` (same plausible copy as the mockup) built in a scratch copy;
the repository itself ships with no episodes, so its build shows the empty
state.

## Design notes

- Bootstrap 5.3 and FontAwesome 6 are **vendored** under `assets/vendor/` — no
  CDN, no remote theme, so the build is self-contained and offline-capable.
- The floating latest-episode card overlaps the hero by 28 px and carries
  `position: relative; z-index: 2` so the hero (which is `position: relative`)
  cannot paint over it. This is the fix for the "card half covered by the blue
  box" review note.
- Subscribe pills are data-driven from `_data/subscribe.yml`, ordered per the
  publication plan (§3): YouTube Music → Spotify → Apple Podcasts → Amazon
  Music → iHeartRadio → RSS. Chips without a registration URL render disabled
  until the one-time registration lands.
- The MIT `LICENSE` file is excluded from the build: on a case-insensitive
  filesystem it collides with the `/license/` page.
