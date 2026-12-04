# Add an episode — 8 steps

Adding an episode is: copy the previous page, swap the front matter from
`metadata.yml`, commit, and let CI do the rest. The validation Action will not
let a broken episode merge.

> **Before your first episode (one-time, by Nathan):** the `posse` Action posts
> to BlueSky with two repo secrets, `BS_HANDLE` and `BS_APP_PASSWORD`. They are
> set once in SETUP.md §3. If a posse run ever posts nothing, the first thing
> to check is that both secrets are still set — the script itself is
> idempotent, so re-running is always safe.

1. **Copy the latest episode file.**
   `cp _episodes/<previous-slug>.md _episodes/<new-slug>.md`

2. **Paste the front matter.** Open the new file and replace **every field
   between the leading `---` lines** with the front-matter block generated from
   the episode's `metadata.yml` (run `python3 tools/episode_meta.py <episode-dir>`).
   Keep all other lines exactly as they are.

3. **Set the page fields that the feed needs.**
   Confirm `slug`, `guid`, `podcast_guid`, `title`, `subtitle`, `date`,
   `duration`, `audio_url`, `transcript_url`, `artwork`, `guest`, `chapters`,
   `credits`, and `license` are all present and non-empty. `duration` is
   `HH:MM:SS` (Apple's format). If `podcast_guid` is missing, mint one:
   `python3 tools/mint_podcast_guid.py _episodes/<new-slug>.md` (never change
   an existing one — it is the episode's Podcasting 2.0 identity).

4. **Add the guest bio and "what this is about".** In the body, fill
   `what_this_is:` (2–3 sentences) and `guest_bio:` from the episode brief.
   Do not invent facts — if a bio detail is not in the brief, leave it out.

5. **Check the audio and artwork URLs.** Both must point at Archive.org
   (`archive.org/download/...`) and the episode's real files. No local
   `.mp3` or `.jpg` in the repo.

6. **Build and validate locally.**
   `bundle exec jekyll build`
   `xmllint --noout _site/feed.xml`
   `python3 tools/check_feed.py _site/feed.xml`
   `python3 tools/mint_podcast_guid.py --check`

7. **Commit and push.**
   `git add _episodes/ assets/ _data/ feed.xml`
   `git commit -m "Add episode <slug>"`
   `git push`

8. **Confirm the merge.** Watch the `validate` Action turn green, then merge
   the PR. The `posse` Action posts the link card to BlueSky and records the
   post URL in the episode's `syndication:` list. Check the episode page and
   the BlueSky post both exist before you move on.

> If something looks wrong at any step, stop and send a screenshot to Nathan.
> A red `validate` build means the episode is not publishable — never merge over it.
