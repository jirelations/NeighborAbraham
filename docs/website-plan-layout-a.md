# Neighbor Abraham — Website Plan (Layout A: Hero Overlay)

Version: v1 draft (2026-12-03). Chosen layout: **A — Hero Overlay** (congratulationspod-style),
episode list per B (clean, truncated descriptions). Sketches:
`docs/layout-sketches/layout-A-hero-overlay.svg` (+ B and C for reference).

Stack: **Jekyll + BeautifulJekyll + Bootstrap** on GitHub Pages.
Repo: `nathangibson/neighbor-abraham` (existing scaffold on `main`).

---

## 1. Stack decision

- **BeautifulJekyll** (daattali/beautiful-jekyll) already **ships Bootstrap 5.3**
  and works on GitHub Pages natively via `remote_theme: daattali/beautiful-jekyll`
  (no custom build Action needed; Pages serves it directly, same as today).
  → "Jekyll + BeautifulJekyll + Bootstrap" = one dependency, not two.
  We use BeautifulJekyll's navbar/footer/typography + Bootstrap grid for the
  episode grid and hero layout.
- The existing scaffold (`_episodes/` collection, `feed.xml` as Liquid template,
  `_includes/audio.html`-style player, `tools/`, `.github/workflows/`) stays intact;
  BeautifulJekyll replaces only the theme layer, not the data/collection plumbing.
- Alternative considered: vendor the theme into the repo. Rejected: remote_theme
  keeps upgrades simple and needs no new CI. Fallback if Pages ever drops it:
  `bundle add jekyll-theme-beautiful-jekyll` (gem is the same theme).

## 2. Target homepage structure (Layout A)

Vertical stack, 1200 px design width, responsive down to mobile:

1. **Full-bleed hero** (deep blue/black gradient `#0e1633 → #1c2c5e`, per brand
   bible): eyebrow, show title, tagline in BeautifulJekyll display font,
   **big circular play button** → plays the latest episode (native `<audio>`,
   IA enclosure URL), plus "Subscribe" pill top right in navbar.
   Door-motif artwork (existing logo drafts) sits right of the hero or as a
   faint full-bleed background layer (decide at build; see open questions).
2. **Floating latest-episode card** overlapping the hero bottom edge by a SMALL
   amount (~28 px, verified: 72 px covered more than half the card and Nathan
   flagged "current episode is half covered by the header blue box"). White
   card, drop shadow: cover art thumb, "LATEST EPISODE", title, truncated
   description (2 lines), small play button on the right. Click → episode page.
   Data: latest `_episodes/` doc by `date`.
3. **Subscribe row**: "Listen wherever you go" + pills **with platform logos**,
   ordered by platform popularity per `publication-plan.md` §3 (US weekly
   consumers "used most often"): **YouTube/YouTube Music → Spotify → Apple
   Podcasts → Amazon Music → iHeartRadio → RSS feed**. Pills are FontAwesome
   6 brand icons + label (vendored locally in the mockup: `fa-brands fa-youtube`
   etc.; iHeartRadio has no FA brand mark → `fa-solid fa-radio` stand-in;
   Apple Podcasts represented by `fa-brands fa-apple`). Launch set Apple +
   Spotify + RSS stays the minimum per §8 — the rest are data-driven chips that
   activate once registrations land. URLs point at platform pages after
   one-time registration; feed URL is final.
4. **All episodes grid**: Bootstrap row/cols (3 per row, 2 rows on index), each
   card = cover art (IA 3000×3000, square-cropped), title, truncated
   description, date · duration; card clicks through to
   `/<slug>/` show-notes page. "View all →" link to a full archive page.
5. **Footer**: BeautifulJekyll footer + subscribe mini-pills + CC BY 4.0 line
   with attribution string.

## 3. Episode page (show notes)

The existing `_layouts/episode.html` (player, transcript, chapters, licence)
is kept but re-chained onto BeautifulJekyll's `layout: post` so typography and
chrome match the homepage. Contents per episode page:

- Header: cover art, episode #/title, publish date, duration.
- Native audio player (enclosure = stable Archive.org `/download/` URL).
- Show notes (front matter `description` + notes body).
- Timestamped **chapters** (from `metadata.yml` / episode front matter).
- **Transcript** (VTT on Archive.org, linked or inline — decide at build).
- CC BY 4.0 licence line + attribution string (per brand bible).
- Subscribe links, consistent with homepage.

Every episode already renders at `/<slug>/` (`collections.episodes.permalink`),
so SEO/permalinks stay as the existing scaffold defines them.

## 4. Config / file-level changes

| File | Change |
|---|---|
| `_config.yml` | Add `remote_theme: daattali/beautiful-jekyll`; drop `plugins:` duplicates BeautifulJekyll already runs (jekyll-seo-tag, jekyll-sitemap — keep either, remove the other's double-load); keep `collections`, `permalink: /:slug/`, `baseurl: /neighbor-abraham`, `feed.xml` LFS/exclude rules. Add BeautifulJekyll navbar params (title "Neighbor Abraham", links: Episodes/About/Contact, Subscribe button). |
| `Gemfile` | Add `gem "jekyll-theme-beautiful-jekyll"` (or rely on remote_theme only). |
| `index.html` | New `layout: home` (BeautifulJekyll) with custom includes for hero/card/subscribe/grid. |
| `assets/css/` | `main.scss` → add `custom.scss` partial: hero gradient, play button, floating card shadow, pill buttons, door-art layer. Keep brand palette (`--na-blue: #16234d; --na-accent: #e8862e`). |
| `_layouts/episode.html` | Re-chain on BeautifulJekyll `post` layout; keep player/transcript/chapters/licence includes. |
| `_includes/` | New: `hero.html`, `latest-episode-card.html`, `subscribe-pills.html`, `episode-grid.html`. Reuse existing audio/transcript/licence includes. |
| `feed.xml`, `_data/channel.yml`, `tools/`, workflows | **Unchanged** (feed is theme-independent Liquid). |
| `about.md`, `license.md` | Re-skin to BeautifulJekyll `page` layout (existing content kept). |

## 5. Build & verify (before anything touches `main`)

Working rule (standing): **never `git push`; Nathan pushes.** Branch + worktree
`website-redesign`, preview locally, then he merges.

1. `bundle install` in the worktree; `git submodule update --init --recursive`
   if any submodules (none planned here).
2. Local preview: `bundle exec jekyll serve --baseurl /neighbor-abraham`
   (project-site baseurl) on a free port.
3. Verify, not eyeball:
   - `feed.xml` still parses (`xmllint`), contains item for each `_episodes/*.md`.
   - Enclosure `curl -I` → `Content-Type: audio/mp4|mpeg`, `Accept-Ranges: bytes`,
     exact byte size matches front matter `size:`; `afinfo` duration == `duration:`.
   - Homepage: latest episode by `date` is the one in the floating card;
     grid shows remaining episodes, truncated descriptions ≤ 2 lines, every card
     links to `/<slug>/`.
   - Player: click play → audio loads from IA URL (browser network tab shows the
     request; player is not stuck at 0:00 — see course-sites skill gotcha re:
     harness browsers not fetching media).
   - Responsive: 1200 / 768 / 375 px — hero play button and pills don't overflow.
   - Lighthouse pass if available; at minimum no 404s
     (`html-proofer` offline run like the courses repo's `rake proof`).
4. BlueSky POSSE + validate workflows run on merge as before (they only watch
   `_episodes/` changes and the build).

## 6. Rollout order

1. Theme swap + config (hero placeholder, no content changes) → site builds,
   existing episode pages render under BeautifulJekyll chrome. ✅ gate.
2. Homepage hero + floating latest-episode card + play button. ✅ gate (audio plays).
3. Subscribe pills (Apple/Spotify/RSS real URLs). ✅ gate (links resolve).
4. Episode grid + "View all" archive page. ✅ gate (all cards link to real pages).
5. Episode page polish (chapters/transcript display), footer licence.
6. Asset pass: door-motif artwork sized for hero, favicon, OG image
   (config already points OG at `cover-3000.jpg`).
7. Nathan reviews preview → pushes → Pages build (existing `pages.yml`).

## 7. Open questions (non-blocking for sketching; decide at build)

- **Hero background**: use the existing door-motif logo draft (SVG/JPG in
  "logo ideas") as the hero's right-side artwork, cropped full-bleed, or as a
  subtle watermark over the gradient? (Recommend: right-side composition like
  Layout A sketch; full-bleed photo only if a suitable image exists.)
- **Play button → player depth**: floating card play vs big hero play — both
  should start the *same* latest-episode audio (single `<audio>` element).
- Archive page: new `archive.html` (BeautifulJekyll `page`) listing all
  episodes — confirm we want it (recommend yes, SEO + "View all" target).
- Transcripts: inline HTML on the episode page vs link to the IA VTT file.
  (Recommend: inline expandable, per Beamly SEO advice.)
- Amazon Music chip: add to subscribe row if/when registered (publication plan
  has Amazon in launch set? §8 says Apple+Spotify+feed is complete for launch —
  start with those three, chip row is data-driven so adding is trivial).

## 8. Sources

- Layout inspirations: congratulationspod.com (hero + player on art),
  construction-disruption.com (latest-episode section + list),
  theverticalspace.net (subscription prominence), afrobility.com (clean list).
- Design rationale: beamly.com/podcast-website-examples (features that make a
  good podcast site: player on homepage, subscribe buttons in nav/footer,
  per-episode pages, truncated episode lists).
- Publication pipeline: `podcast/workspace/references/publication-plan.md`
  (feed polling, subscribe set, no per-episode submission),
  `production-pipeline.md`, `episode-metadata-spec.md`, brand-bible.md.
- Recommended reading on pages build: course-sites skill gotchas (clean-URL
  server, baseurl doubling, extensionless permalinks) apply where relevant.
