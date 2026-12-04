# Setup — run once, by Nathan

Copy-paste sequence to create the repo and get the site + feed + POSSE running.
Everything is free and hosted on GitHub. You run this once; after that,
episodes are added with [ADD-EPISODE.md](ADD-EPISODE.md).

## 0. Prerequisites

- A GitHub account with the `gh` CLI authenticated (`gh auth login`).
- Git installed.

## 1. Create the repo and push this scaffold

```bash
gh repo create nathangibson/neighbor-abraham --public --source=. --push
```

## 2. Turn on GitHub Pages

```bash
gh api repos/nathangibson/neighbor-abraham/pages \
  -X POST -f 'source[branch]=main' -f 'source[path]=/'
```

Your site is now at https://nathangibson.github.io/neighbor-abraham/

## 3. Add the BlueSky app password as a repo secret

Run once, before the first episode. Without these two secrets the `posse`
Action cannot post, so the first real run should be the trailer after this.

1. In BlueSky (Settings → App Passwords) create an app password **named
   `neighbor-abraham-github`** with posting permission. It is a revocable
   token, not your login password. BlueSky shows it **once** — save it in the
   password manager next to the podcast's other credentials. If it is lost,
   delete and re-create it; the Action does not care about the name.
2. Confirm the show's handle (e.g. `neighborabraham.bsky.social`);
   `BS_HANDLE` must be exactly what the account uses.
3. Add the two Actions secrets:

```bash
gh secret set BS_HANDLE -b "neighborabraham.bsky.social"
gh secret set BS_APP_PASSWORD   # type or paste the app password when prompted
```

4. Verify (first real post): publish the trailer the normal way
   (ADD-EPISODE.md) and check the post on
   `https://bsky.app/profile/<handle>/`. If the `posse` Action fails with
   "Authentication Required" or "Invalid Token", the app password was mistyped
   or regenerated — re-create it and `gh secret set BS_APP_PASSWORD` again,
   then re-run the failed Action from the Actions tab (the script is
   idempotent: a re-run never double-posts).

> The `posse` workflow reads only these two secrets. Never commit the app
> password — if a value matches `BS_` in a pushed file, treat the app
> password as compromised and re-create it.

## 4. Set the real contact email

The owner/contact address is set to `neighbor@neighborabraham.com` in
`_data/channel.yml`, `about.md`, and `license.md`; change it in those three
places if the inbox changes.

## 5. Add your cover art

Drop a 3000×3000 `cover-3000.jpg` into `assets/art/` (also staged on
Archive.org at `https://archive.org/download/neighbor-abraham-cover/cover-3000.jpg`),
or update the `itunes_image` href in `_data/channel.yml` to point at the
Archive.org copy. Recenter the wordmark at 60 px per the brand bible.

## 6. Push and confirm

```bash
git add -A && git commit -m "Configure channel metadata and artwork" && git push
```

1. The `validate` Action builds the site and checks the feed — it must go green.
2. The `pages` Action builds and deploys the site. In **Settings → Pages** the
   source must be **GitHub Actions** (not "Deploy from a branch"); `validate`
   alone never publishes anything. The deploy job uses
   `.github/workflows/pages.yml`.
3. Open the site and confirm the homepage, About, License, and empty feed render.
4. Confirm `https://jirelations.github.io/NeighborAbraham/feed.xml` opens.

## 7. Toolchain (separate card)

`tools/episode_meta.py` and `tools/posse_bluesky.py` are the automation backing
steps 2 and 8 of ADD-EPISODE.md. `episode_meta.py` is delivered by the
metadata-toolchain task; `posse_bluesky.py` is in this repo already.

## If Pages shows a build error

- Read the failing `validate` run log — most failures are a missing front-matter
  field or a bad URL that `xmllint` caught.
- Check `bundle exec jekyll build` locally; fix and push again.
