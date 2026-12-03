# Bharath Krishna — website & blog

A Jekyll site built for **GitHub Pages** (free hosting, no build setup needed).

## Publish it
1. Create a new GitHub repo named **`<your-username>.github.io`** (public).
2. Upload everything in this folder to it (or `git push`).
3. Repo → **Settings → Pages** → Source: *Deploy from a branch* → `main` / `(root)` → Save.
4. In a minute or two the site is live at `https://<your-username>.github.io`.

Using a different repo name (e.g. `website`)? Set `baseurl: "/website"` in `_config.yml`.

## Write a blog post
Add a file to `_posts/` named `YYYY-MM-DD-my-title.md`:

```markdown
---
title: "My post title"
tags: [guitar, practice]
cover: /assets/img/stage-3.jpg   # optional
---

Write in Markdown here.
```

You can do this right in the GitHub web editor ("Add file → Create new file") — the site rebuilds automatically.

## Edit things
- Contact details, SoundCloud link: `_config.yml`
- Home page text: `index.html`
- Colours & fonts: `assets/css/style.css` (variables at the top)
- Photos: `assets/img/`

## Preview locally (optional)
```
bundle install
bundle exec jekyll serve
```

## Embed SoundCloud in a post
Paste this line anywhere in a post (use the track's or playlist's SoundCloud link):

```
{% include soundcloud.html url="https://soundcloud.com/bharath-krishna-507638727/track-name" %}
```

Add `height="166"` for a slim single-track player.
