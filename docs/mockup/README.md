# Homepage mockup — Layout A (Hero Overlay)

Static HTML/CSS preview of the Neighbor Abraham homepage implementing **Layout A**
from `docs/layout-sketches/layout-A-hero-overlay.svg` (the chosen layout; B and C
exist as alternates). This is a visual review artifact **before any Jekyll work** —
it does not use BeautifulJekyll and does not touch the scaffold's `_config.yml`,
`_layouts/`, `_includes/`, or `feed.xml`.

## How to open it

Open `index.html` directly in a browser, or serve the folder:

```bash
cd docs/mockup
python3 -m http.server 8791
# → http://127.0.0.1:8791/
```

Bootstrap 5.3 is vendored locally (`assets/vendor/bootstrap.min.css`) and
FontAwesome 6.5.2 (brand + solid icon fonts) is vendored at
`assets/vendor/fontawesome/`, so the mockup works offline and has no dependency
on BeautifulJekyll or a CDN.

## What is real vs. placeholder

**Real / final intent**
- Brand palette (CSS variables in `assets/css/mockup.css`):
  `--na-blue: #16234d`, `--na-hero: #0e1633`, `--na-accent: #e8862e`.
- Hero gradient `#0e1633 → #1c2c5e`, show title, exact tagline from the brand bible.
- Section order per layout A: hero → floating latest-episode card → subscribe row
  → episode grid → footer with the CC BY 4.0 line.
- The floating latest-episode card overlaps the hero by only **28 px** (was 72 px —
  covered more than half the card; Nathan flagged it, fixed 2026-12-03).
- Subscribe pills carry **platform logos** (FontAwesome brand icons) in the
  publication plan's popularity order (§3): YouTube Music → Spotify → Apple
  Podcasts → Amazon Music → iHeartRadio → RSS feed.
- The RSS pill links to the planned final feed URL
  (`https://nathangibson.github.io/neighbor-abraham/feed.xml`).
- Door-motif artwork is hand-written flat SVG (a door opening onto light),
  no photos.

**Placeholder (clearly marked for the review)**
- Episode data (titles, descriptions, dates, durations) is plausible copy for
  visual review; the only anchored item is the floating card's
  "S1E1 · When the adults disagree about the child".
- All episode cards and the "View all" link point to `href="#"` — episode pages
  do not exist yet.
- All platform pills except RSS are `#` placeholders: platform URLs only exist
  after one-time registration (publication plan §8 — Apple + Spotify + feed is
  the launch minimum; the other chips activate once registrations land).
- The hero play button and the card play button are **visual only** — no audio
  is hosted yet. A comment in `index.html` marks where the first real
  Archive.org enclosure URL goes.
- About / Contact nav links are placeholders (`aria-disabled="true"`).
- Cover art reuses three door-motif SVG variants (deep/mid/light blue) until
  real 3000×3000 artwork exists.
- No analytics, no monetization, no email-gate — per the show's non-commercial,
  CC BY 4.0 charter.
