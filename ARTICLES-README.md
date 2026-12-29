# Publishing a new article (the 3-minute routine)

Every article on the site now has two pieces:

1. **A landing page** — `articles/<slug>.html` on your own domain.
2. **A share card** — `images/share/<slug>.jpg`, the 1200×630 image that Facebook,
   LinkedIn and WhatsApp display. It carries the article photo, the outlet name,
   your circular portrait and your name.

The share buttons on your Articles & Essays section point at the landing page, so
every share shows your card. The "Read on …" button still sends people straight to
the publisher.

---

## When a new article is published

**1. Save the article photo** into `images/` — for example `images/my-new-topic.jpg`.
Landscape, at least 1200 px wide if you can get it.

**2. Add an entry to `tools/articles.py`.** Copy an existing block and change the fields:

```python
    {
        "slug": "my-new-topic",
        "title": "The headline exactly as published",
        "outlet": "The Daily Star",
        "url": "https://www.thedailystar.net/...",
        "image": "images/my-new-topic.jpg",
        "date": "January 15, 2027",
        "lang": "en",                       # use "bn" for Bangla articles
        "deck": "One sentence under the headline.",
        "excerpt": (
            "Two or three sentences in your own words. This is what Facebook "
            "shows as the description, and what the landing page displays."
        ),
    },
```

Optional field: `"focus": 0.0` keeps the top of the photo when cropping to
1200×630 (0 = top, 0.45 = default, 1 = bottom). Useful when a face or caption sits
near an edge.

**3. Run the generator** from the repository root:

```
python3 tools/build_articles.py
```

It writes the card, writes the landing page, and saves a ready-to-paste
Articles & Essays card into `tools/index-cards.html`.

**4. Paste the new card** from `tools/index-cards.html` into `index.html`, just
after `<div class="blog-grid">`, so the newest article appears first.

**5. Commit and push.** Then open
[Facebook's Sharing Debugger](https://developers.facebook.com/tools/debug/) and
[LinkedIn's Post Inspector](https://www.linkedin.com/post-inspector/), paste the
landing page URL into each, and click Scrape Again. This is only needed the first
time a URL is shared; it forces them to fetch the new card rather than a cached one.

---

## One-time setup on your Mac

```
pip3 install pillow
```

The generator looks for fonts in this order:

* Latin — `fonts/` in the repo, then Arial or Helvetica from the system.
* Bangla — `fonts/kalpurush.ttf`, then `fonts/NotoSansBengali-*.ttf`, then
  Kohinoor Bangla from macOS.

`fonts/NotoSansBengali-Bold.ttf` and `-Regular.ttf` are included, so Bangla cards
work out of the box. If you want the cards to use Kalpurush like the rest of the
site, drop `kalpurush.ttf` into `fonts/` and rerun — the script will prefer it.

---

## Why the card can't come from the publisher

Facebook builds its preview from the Open Graph tags on whatever URL is shared. Share
`thedailystar.net/...` and you get The Daily Star's card, with no room for an author
name or photo — their page, their tags. The only way your name and portrait appear is
if they are part of the preview image itself, on a page you control. That is what the
landing pages do: your card, your domain, and a prominent button that sends the reader
on to the publisher.
