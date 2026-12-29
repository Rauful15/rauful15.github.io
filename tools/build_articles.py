#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_articles.py  —  builds one social share card and one landing page
per entry in tools/articles.py.

Run from the repository root:

    python3 tools/build_articles.py

Requires Pillow:  pip3 install pillow

Outputs
    images/share/<slug>.jpg     1200x630 card used as og:image
    articles/<slug>.html        landing page that carries the card
and prints the Articles & Essays card HTML for index.html.
"""

import html
import json
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow is not installed. Run:  pip3 install pillow")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from articles import ARTICLES, AUTHOR, SITE  # noqa: E402

CARD_W, CARD_H = 1200, 630

# ---------------------------------------------------------------- fonts
LATIN_BOLD = [
    "fonts/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
LATIN_REG = [
    "fonts/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
]
BANGLA_BOLD = [
    "fonts/kalpurush.ttf",
    "fonts/NotoSansBengali-Bold.ttf",
    "/Library/Fonts/kalpurush.ttf",
    "/System/Library/Fonts/Supplemental/Kohinoor Bangla.ttc",
]
BANGLA_REG = [
    "fonts/kalpurush.ttf",
    "fonts/NotoSansBengali-Regular.ttf",
    "/Library/Fonts/kalpurush.ttf",
    "/System/Library/Fonts/Supplemental/Kohinoor Bangla.ttc",
]


def pick(candidates):
    for c in candidates:
        p = Path(c)
        if not p.is_absolute():
            p = ROOT / c
        if p.exists():
            return str(p)
    return None


def font(size, bold=True, lang="en"):
    paths = (BANGLA_BOLD if bold else BANGLA_REG) if lang == "bn" else (LATIN_BOLD if bold else LATIN_REG)
    path = pick(paths)
    if not path:
        sys.exit("No usable %s font found. Put one in the fonts/ folder." % lang)
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- card
def circular(path, size, ring=5, ring_rgba=(110, 231, 208, 255)):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = min(w, h)
    left = (w - s) // 2
    top = int((h - s) * 0.06)
    im = im.crop((left, top, left + s, top + s)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4, size * 4], fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size + ring * 2, size + ring * 2), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse([0, 0, size + ring * 2 - 1, size + ring * 2 - 1], fill=ring_rgba)
    out.paste(im, (ring, ring), mask)
    return out


def is_bengali(ch):
    return "\u0980" <= ch <= "\u09ff"


def split_runs(text):
    """Split a string into runs of Bengali and non-Bengali so each run can be
    drawn with a font that actually has the glyphs."""
    runs, cur, cur_bn = [], "", None
    for ch in text:
        bn = is_bengali(ch)
        if ch == " " and cur_bn is not None:
            bn = cur_bn            # keep spaces with the run they follow
        if cur_bn is None or bn == cur_bn:
            cur += ch
            cur_bn = bn
        else:
            runs.append((cur, cur_bn))
            cur, cur_bn = ch, bn
    if cur:
        runs.append((cur, cur_bn))
    return runs


def draw_mixed(d, xy, text, size, bold, fill):
    """Draw a line that may mix Bengali and Latin, switching fonts per run."""
    x, y = xy
    for run, bn in split_runs(text):
        lang = "bn" if bn else "en"
        f = font(size, bold, lang)
        d.text((x, y), run, font=f, fill=fill, language=lang)
        x += d.textlength(run, font=f, language=lang)
    return x


def cover(path, w, h, focus=0.45):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    im = im.resize((max(w, int(sw * scale)), max(h, int(sh * scale))), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * focus)
    return im.crop((x, y, x + w, y + h))


def build_card(art):
    lang = art.get("lang", "en")
    photo = ROOT / art["image"]
    if not photo.exists():
        sys.exit("Missing image for %s: %s" % (art["slug"], art["image"]))

    card = cover(str(photo), CARD_W, CARD_H, art.get("focus", 0.45)).convert("RGBA")

    # bottom scrim so the byline always reads
    scrim = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for i in range(340):
        y = CARD_H - 340 + i
        sd.rectangle([0, y, CARD_W, y + 1], fill=(5, 8, 24, int(252 * (i / 340) ** 1.35)))
    card = Image.alpha_composite(card, scrim)

    layer = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # outlet chip, top left
    chip_lang = "bn" if lang == "bn" else "en"
    chip_text = art["outlet"] if lang == "bn" else art["outlet"].upper()
    f_chip = font(22 if lang == "bn" else 20, True, chip_lang)
    cw = d.textbbox((0, 0), chip_text, font=f_chip, language=chip_lang)[2] + 44
    d.rounded_rectangle([56, 52, 56 + cw, 104], radius=26, fill=(6, 10, 28, 175),
                        outline=(255, 255, 255, 175), width=2)
    d.text((78, 64 if lang == "bn" else 67), chip_text, font=f_chip,
           fill=(255, 255, 255, 255), language=chip_lang)

    # byline, bottom left
    avatar = circular(str(ROOT / AUTHOR["photo"]), 104)
    layer.paste(avatar, (56, CARD_H - 170), avatar)

    if lang == "bn":
        name, role = AUTHOR["name_bn"], AUTHOR["role_bn"]
    else:
        name, role = AUTHOR["name_en"], AUTHOR["role_en"]

    draw_mixed(d, (186, CARD_H - 162), name, 38, True, (255, 255, 255, 255))
    draw_mixed(d, (188, CARD_H - 106), "%s  ·  %s" % (role, AUTHOR["domain"]),
               22, False, (205, 218, 242, 255))

    # brand bar along the bottom edge
    d.rectangle([0, CARD_H - 8, CARD_W, CARD_H], fill=(110, 231, 208, 255))
    d.rectangle([0, CARD_H - 8, int(CARD_W * 0.45), CARD_H], fill=(79, 70, 229, 255))

    out = Image.alpha_composite(card, layer).convert("RGB")
    dest = ROOT / "images" / "share" / ("%s.jpg" % art["slug"])
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(dest, quality=90, optimize=True, progressive=True)
    return dest


# ---------------------------------------------------------------- page
PAGE = """<!DOCTYPE html>
<html lang="{pagelang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — {author_label}</title>
<meta name="description" content="{meta_desc}">
<meta name="author" content="{author}">
<meta name="theme-color" content="#1e1b4b">
<link rel="canonical" href="{page_url}">

<meta property="og:type" content="article">
<meta property="og:url" content="{page_url}">
<meta property="og:site_name" content="{author}">
<meta property="og:locale" content="{og_locale}">
<meta property="og:title" content="{title} — {author_label}">
<meta property="og:description" content="{meta_desc}">
<meta property="og:image" content="{card_url}">
<meta property="og:image:secure_url" content="{card_url}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title} — {author_label}">
<meta property="article:author" content="{author}">
<meta property="article:publisher" content="{outlet}">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title} — {author_label}">
<meta name="twitter:description" content="{meta_desc}">
<meta name="twitter:image" content="{card_url}">
<meta name="twitter:image:alt" content="{title} — {author_label}">

<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' rx='22' fill='%234f46e5'/%3E%3Ctext x='50' y='69' font-family='Helvetica,Arial,sans-serif' font-size='50' font-weight='bold' fill='white' text-anchor='middle'%3ERA%3C/text%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Bengali:wght@400;600;700&display=swap" rel="stylesheet">
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">

<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "NewsArticle",
  "headline": "{json_title}",
  "description": "{json_desc}",
  "image": "{card_url}",
  "url": "{page_url}",
  "isBasedOn": "{article_url}",
  "author": {{ "@type": "Person", "name": "{author}", "url": "{site}/" }},
  "publisher": {{ "@type": "Organization", "name": "{json_outlet}" }}
}}
</script>

<style>
  @font-face {{
    font-family: 'Kalpurush';
    src: url('../fonts/kalpurush.woff2') format('woff2'),
         url('https://cdn.jsdelivr.net/gh/maateen/bangla-web-fonts@master/fonts/kalpurush/kalpurush.woff2') format('woff2');
    font-display: swap;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  :root {{
    --primary: #4f46e5;
    --secondary: #06b6d4;
    --dark: #111827;
    --gray: #44506b;
    --gradient: linear-gradient(135deg, var(--primary), var(--secondary));
  }}
  body {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--dark);
    background: #f6f7fb;
    line-height: 1.65;
    -webkit-text-size-adjust: 100%;
  }}
  [lang="bn"], .bn {{
    font-family: 'Kalpurush', 'Noto Sans Bengali', 'Hind Siliguri', sans-serif;
  }}
  .topbar {{
    background: rgba(255,255,255,0.92);
    backdrop-filter: blur(14px);
    border-bottom: 1px solid rgba(79,70,229,0.14);
    position: sticky; top: 0; z-index: 50;
  }}
  .topbar-inner {{
    max-width: 820px; margin: 0 auto; padding: 0.85rem 1.25rem;
    display: flex; align-items: center; gap: 0.7rem;
  }}
  .brand-mark {{
    width: 40px; height: 40px; border-radius: 12px; background: var(--gradient);
    color: #fff; display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 0.95rem; flex-shrink: 0;
  }}
  .brand-text strong {{ display: block; font-size: 0.98rem; letter-spacing: -0.02em; }}
  .brand-text span {{ display: block; font-size: 0.72rem; color: var(--gray); font-weight: 600; }}
  .topbar a {{ text-decoration: none; color: inherit; display: flex; align-items: center; gap: 0.7rem; }}
  .topbar .back {{
    margin-left: auto; font-size: 0.86rem; font-weight: 700; color: var(--primary);
    background: rgba(79,70,229,0.08); border: 1px solid rgba(79,70,229,0.18);
    padding: 0.5rem 0.9rem; border-radius: 999px; white-space: nowrap;
  }}

  main {{ max-width: 820px; margin: 0 auto; padding: 1.75rem 1.25rem 3.5rem; }}

  .hero {{
    border-radius: 22px; overflow: hidden; position: relative;
    box-shadow: 0 18px 44px rgba(31,41,55,0.14); background: #0b1222;
    aspect-ratio: 1200 / 630;
  }}
  .hero img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .chip {{
    position: absolute; top: 1rem; left: 1rem;
    background: rgba(8,12,32,0.72); color: #fff; border: 1px solid rgba(255,255,255,0.3);
    backdrop-filter: blur(8px);
    font-size: 0.74rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
    padding: 0.4rem 0.8rem; border-radius: 999px;
  }}
  .chip[lang="bn"] {{ text-transform: none; letter-spacing: 0; font-size: 0.85rem; }}

  h1 {{
    font-size: clamp(1.75rem, 4.6vw, 2.75rem);
    line-height: 1.18; letter-spacing: -0.025em; margin: 1.9rem 0 0.75rem;
  }}
  h1[lang="bn"] {{ line-height: 1.45; letter-spacing: 0; }}
  .deck {{ font-size: clamp(1.02rem, 2.1vw, 1.2rem); color: var(--gray); margin-bottom: 1.6rem; }}
  .deck[lang="bn"] {{ line-height: 1.9; }}

  .byline {{
    display: flex; align-items: center; gap: 0.9rem;
    padding: 1rem 1.15rem; background: #fff; border: 1px solid rgba(79,70,229,0.14);
    border-radius: 18px; box-shadow: 0 10px 26px rgba(31,41,55,0.07);
  }}
  .byline img {{ width: 56px; height: 56px; border-radius: 50%; object-fit: cover;
                 border: 3px solid rgba(6,182,212,0.45); flex-shrink: 0; }}
  .byline .who {{ font-weight: 700; font-size: 1.02rem; line-height: 1.3; }}
  .byline .what {{ font-size: 0.86rem; color: #55617d; }}

  .excerpt {{
    background: #fff; border: 1px solid rgba(79,70,229,0.12); border-radius: 20px;
    padding: 1.6rem 1.5rem; margin: 1.4rem 0 1.6rem;
    box-shadow: 0 10px 26px rgba(31,41,55,0.06);
    font-size: 1.06rem; color: #3a4560;
  }}
  .excerpt[lang="bn"] {{ line-height: 2; }}
  .excerpt .note {{
    display: block; margin-top: 1.1rem; padding-top: 1.1rem;
    border-top: 1px solid rgba(79,70,229,0.12);
    font-size: 0.9rem; color: #6b7390;
  }}

  .cta {{
    display: inline-flex; align-items: center; justify-content: center; gap: 0.6rem;
    background: var(--gradient); color: #fff; text-decoration: none;
    font-weight: 700; font-size: 1.02rem; padding: 1rem 1.7rem; border-radius: 999px;
    box-shadow: 0 12px 28px rgba(79,70,229,0.32);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
  }}
  .cta:hover {{ transform: translateY(-3px); box-shadow: 0 18px 38px rgba(79,70,229,0.42); }}

  .share {{
    margin-top: 2.1rem; padding-top: 1.4rem; border-top: 1px solid rgba(79,70,229,0.14);
    display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap;
  }}
  .share-label {{
    font-size: 0.72rem; font-weight: 800; letter-spacing: 0.12em;
    text-transform: uppercase; color: #6b7390; margin-right: 0.3rem;
  }}
  .share-btn {{
    width: 42px; height: 42px; border-radius: 50%; border: 1px solid rgba(79,70,229,0.16);
    background: rgba(79,70,229,0.06); color: #44506b; cursor: pointer;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 0.95rem; transition: all 0.22s ease; font-family: inherit;
  }}
  .share-btn:hover {{ transform: translateY(-3px); color: #fff; }}
  .share-btn[data-net="facebook"]:hover {{ background: #1877F2; border-color: #1877F2; }}
  .share-btn[data-net="linkedin"]:hover {{ background: #0077B5; border-color: #0077B5; }}
  .share-btn[data-net="twitter"]:hover {{ background: #0f1419; border-color: #0f1419; }}
  .share-btn[data-net="whatsapp"]:hover {{ background: #25D366; border-color: #25D366; }}
  .share-btn[data-net="copy"]:hover {{ background: var(--primary); border-color: var(--primary); }}
  .share-btn.share-native {{ display: none; }}
  body.has-native-share .share-btn.share-native {{ display: inline-flex; }}

  .more {{
    margin-top: 2.5rem; text-align: center; font-size: 0.95rem; color: var(--gray);
  }}
  .more a {{ color: var(--primary); font-weight: 700; text-decoration: none; }}

  footer {{
    background: linear-gradient(135deg, #1e1b4b 0%, #312e81 55%, #0e7490 100%);
    color: rgba(255,255,255,0.86); padding: 2rem 1.25rem; text-align: center;
    font-size: 0.88rem;
  }}
  footer a {{ color: #6ee7d0; text-decoration: none; font-weight: 600; }}

  .toast {{
    position: fixed; left: 50%; bottom: 2rem; transform: translate(-50%, 1.5rem);
    background: #111827; color: #fff; padding: 0.75rem 1.25rem; border-radius: 999px;
    font-size: 0.9rem; font-weight: 600; opacity: 0; pointer-events: none;
    transition: opacity 0.25s ease, transform 0.25s ease; z-index: 99;
    box-shadow: 0 16px 36px rgba(0,0,0,0.28);
  }}
  .toast.visible {{ opacity: 1; transform: translate(-50%, 0); }}

  @media (max-width: 600px) {{
    main {{ padding: 1.1rem 1rem 2.5rem; }}
    .hero {{ border-radius: 16px; }}
    .excerpt {{ padding: 1.2rem 1.1rem; font-size: 1rem; }}
    .cta {{ width: 100%; }}
  }}
</style>
</head>
<body>

<div class="topbar">
  <div class="topbar-inner">
    <a href="{site}/" aria-label="Rauful Alam — home">
      <span class="brand-mark">RA</span>
      <span class="brand-text">
        <strong>Rauful Alam, Ph.D.</strong>
        <span>Drug Discovery Scientist</span>
      </span>
    </a>
    <a class="back" href="{site}/#blog">All articles</a>
  </div>
</div>

<main>
  <div class="hero">
    <img src="../{image}" alt="{title_attr}">
    <span class="chip"{chip_lang_attr}>{outlet}</span>
  </div>

  <h1{lang_attr}>{title}</h1>
  <p class="deck"{lang_attr}>{deck}</p>

  <div class="byline">
    <img src="../{photo}" alt="{author}">
    <div>
      <div class="who"{lang_attr}>{author_display}</div>
      <div class="what"{lang_attr}>{byline_line}</div>
    </div>
  </div>

  <div class="excerpt"{lang_attr}>
    {excerpt}
    <span class="note">{note}</span>
  </div>

  <a class="cta" href="{article_url}" target="_blank" rel="noopener"{lang_attr}>
    {cta} <i class="fas fa-arrow-right"></i>
  </a>

  <div class="share" role="group" aria-label="Share this article">
    <span class="share-label">Share</span>
    <button type="button" class="share-btn" data-net="facebook" onclick="sharePage('facebook')" aria-label="Share on Facebook"><i class="fab fa-facebook-f"></i></button>
    <button type="button" class="share-btn" data-net="linkedin" onclick="sharePage('linkedin')" aria-label="Share on LinkedIn"><i class="fab fa-linkedin-in"></i></button>
    <button type="button" class="share-btn" data-net="twitter" onclick="sharePage('twitter')" aria-label="Share on X"><i class="fab fa-twitter"></i></button>
    <button type="button" class="share-btn" data-net="whatsapp" onclick="sharePage('whatsapp')" aria-label="Share on WhatsApp"><i class="fab fa-whatsapp"></i></button>
    <button type="button" class="share-btn" data-net="copy" onclick="sharePage('copy')" aria-label="Copy link"><i class="fas fa-link"></i></button>
    <button type="button" class="share-btn share-native" data-net="native" onclick="sharePage('native')" aria-label="More sharing options"><i class="fas fa-share-nodes"></i></button>
  </div>

  <p class="more">More writing on chemistry, drug discovery and education at
     <a href="{site}/#blog">rauful15.github.io</a></p>
</main>

<footer>
  <p><strong>Rauful Alam, Ph.D.</strong> · Drug Discovery Scientist &amp; Medicinal Chemistry Consultant</p>
  <p style="margin-top:0.4rem;"><a href="{site}/">rauful15.github.io</a> · <a href="mailto:rauful.alam15@gmail.com">rauful.alam15@gmail.com</a></p>
</footer>

<div id="toast" class="toast" role="status" aria-live="polite"></div>

<script>
  var SHARE_URL = "{page_url}";
  var SHARE_TITLE = {js_title};

  function toast(msg) {{
    var t = document.getElementById('toast');
    t.textContent = msg; t.classList.add('visible');
    clearTimeout(t._h); t._h = setTimeout(function () {{ t.classList.remove('visible'); }}, 2200);
  }}

  function copyLink(text) {{
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (res, rej) {{
      var a = document.createElement('textarea');
      a.value = text; a.style.position = 'fixed'; a.style.top = '-1000px';
      document.body.appendChild(a); a.select();
      try {{ document.execCommand('copy') ? res() : rej(); }} catch (e) {{ rej(e); }}
      finally {{ document.body.removeChild(a); }}
    }});
  }}

  function sharePage(net) {{
    var u = encodeURIComponent(SHARE_URL), t = encodeURIComponent(SHARE_TITLE);
    if (net === 'copy') {{
      copyLink(SHARE_URL).then(function () {{ toast('Link copied to clipboard'); }})
                         .catch(function () {{ toast('Could not copy the link'); }});
      return;
    }}
    if (net === 'native') {{
      if (navigator.share) {{ navigator.share({{ title: SHARE_TITLE, url: SHARE_URL }}).catch(function () {{}}); }}
      else {{ copyLink(SHARE_URL).then(function () {{ toast('Link copied to clipboard'); }}); }}
      return;
    }}
    var map = {{
      facebook: 'https://www.facebook.com/sharer/sharer.php?u=' + u,
      linkedin: 'https://www.linkedin.com/sharing/share-offsite/?url=' + u,
      twitter:  'https://twitter.com/intent/tweet?url=' + u + '&text=' + t,
      whatsapp: 'https://api.whatsapp.com/send?text=' + t + '%20' + u
    }};
    if (map[net]) window.open(map[net], '_blank', 'noopener,noreferrer,width=640,height=600');
  }}

  if (navigator.share) document.body.classList.add('has-native-share');
</script>
</body>
</html>
"""

INDEX_CARD = """                    <article class="blog-card"
                             data-share-url="{page_url}"
                             data-share-title="{share_title}">
                        <div class="blog-visual" style="height: clamp(170px, 30vw, 220px); padding: 0; background: #0b1222;">
                            <img src="{image}" alt="{title_attr}" loading="lazy" decoding="async"
                                 style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center;">
                            <div style="position: absolute; inset: 0; z-index: 2;
                                        background: linear-gradient(180deg, rgba(5,8,25,0.35) 0%, rgba(5,8,25,0) 45%, rgba(5,8,25,0.55) 100%);"></div>
                            <span{chip_lang_attr} style="position: absolute; top: 0.9rem; left: 0.9rem; z-index: 3;
                                         background: rgba(8,12,32,0.72); color: #ffffff;
                                         border: 1px solid rgba(255,255,255,0.3);
                                         backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
                                         font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em;
                                         text-transform: uppercase; padding: 0.35rem 0.7rem; border-radius: 999px;">
                                {outlet}
                            </span>
                        </div>
                        <div class="blog-content">
                            <div class="blog-meta"><span class="blog-date">{date}</span></div>
                            <h3{lang_attr} style="font-size: 1.45rem;">{title}</h3>
                            <p{lang_attr}>{deck}</p>
                            <div class="blog-foot">
                                <a href="{article_url}" target="_blank" rel="noopener" class="btn btn-primary">Read on {outlet} &rarr;</a>
                                <div class="share-row" role="group" aria-label="Share this article">
                                    <span class="share-label">Share</span>
                                    <button type="button" class="share-btn" data-net="facebook" onclick="shareArticle('facebook', this)" aria-label="Share on Facebook"><i class="fab fa-facebook-f"></i></button>
                                    <button type="button" class="share-btn" data-net="linkedin" onclick="shareArticle('linkedin', this)" aria-label="Share on LinkedIn"><i class="fab fa-linkedin-in"></i></button>
                                    <button type="button" class="share-btn" data-net="twitter" onclick="shareArticle('twitter', this)" aria-label="Share on X"><i class="fab fa-twitter"></i></button>
                                    <button type="button" class="share-btn" data-net="whatsapp" onclick="shareArticle('whatsapp', this)" aria-label="Share on WhatsApp"><i class="fab fa-whatsapp"></i></button>
                                    <button type="button" class="share-btn" data-net="copy" onclick="shareArticle('copy', this)" aria-label="Copy link"><i class="fas fa-link"></i></button>
                                    <button type="button" class="share-btn share-native" data-net="native" onclick="shareArticle('native', this)" aria-label="More sharing options"><i class="fas fa-share-nodes"></i></button>
                                </div>
                            </div>
                        </div>
                    </article>
"""


def build_page(art, card_path):
    lang = art.get("lang", "en")
    slug = art["slug"]
    page_url = "%s/articles/%s.html" % (SITE, slug)
    card_url = "%s/images/share/%s.jpg" % (SITE, slug)
    author = AUTHOR["name_en"]
    author_display = AUTHOR["name_bn"] if lang == "bn" else AUTHOR["name_en"]

    if lang == "bn":
        byline_line = art.get("outlet_note", "%s-এ প্রকাশিত" % art["outlet"])
        note = "লেখাটি প্রথম প্রকাশিত হয় %s-এ। সম্পূর্ণ লেখা পড়তে উপরের লিংকে যান।" % art["outlet"]
        cta = art.get("cta", "%s-এ পুরো লেখাটি পড়ুন" % art["outlet"])
    else:
        byline_line = "Published in %s%s" % (art["outlet"], (" · " + art["date"]) if art["date"] else "")
        note = "This article was first published in %s. The full piece is on their site." % art["outlet"]
        cta = art.get("cta", "Read the full article on %s" % art["outlet"])

    meta_desc = " ".join(art["excerpt"].split())[:300]
    lang_attr = ' lang="bn"' if lang == "bn" else ""
    chip_lang_attr = ' lang="bn"' if lang == "bn" else ""

    page = PAGE.format(
        pagelang="bn" if lang == "bn" else "en",
        og_locale="bn_BD" if lang == "bn" else "en_US",
        site=SITE,
        page_url=page_url,
        card_url=card_url,
        article_url=art["url"],
        title=html.escape(art["title"]),
        title_attr=html.escape(art["title"], quote=True),
        json_title=art["title"].replace('"', '\\"'),
        json_desc=meta_desc.replace('"', '\\"'),
        json_outlet=art["outlet"].replace('"', '\\"'),
        js_title=json.dumps("%s — %s" % (art["title"], author_display), ensure_ascii=False),
        meta_desc=html.escape(meta_desc, quote=True),
        author=author,
        author_label=html.escape(author_display, quote=True),
        author_display=html.escape(author_display),
        byline_line=html.escape(byline_line),
        outlet=html.escape(art["outlet"]),
        image=art["image"],
        photo=AUTHOR["photo"],
        deck=html.escape(art["deck"]),
        excerpt=html.escape(art["excerpt"]),
        note=html.escape(note),
        cta=html.escape(cta),
        lang_attr=lang_attr,
        chip_lang_attr=chip_lang_attr,
    )

    dest = ROOT / "articles" / ("%s.html" % slug)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")

    snippet = INDEX_CARD.format(
        site=SITE,
        page_url=page_url,
        article_url=art["url"],
        share_title=html.escape("%s — %s" % (art["title"], author_display), quote=True),
        image=art["image"],
        title=html.escape(art["title"]),
        title_attr=html.escape(art["title"], quote=True),
        outlet=html.escape(art["outlet"]),
        date=html.escape(art["date"]),
        deck=html.escape(art["deck"]),
        lang_attr=lang_attr,
        chip_lang_attr=chip_lang_attr,
    )
    return dest, snippet


def main():
    snippets = []
    for art in ARTICLES:
        card = build_card(art)
        page, snippet = build_page(art, card)
        snippets.append(snippet)
        print("  built  %-58s  %s" % (card.relative_to(ROOT), page.relative_to(ROOT)))

    out = ROOT / "tools" / "index-cards.html"
    out.write_text("\n".join(snippets), encoding="utf-8")
    print("\nArticles & Essays cards written to %s" % out.relative_to(ROOT))
    print("Paste them inside <div class=\"blog-grid\"> in index.html.\n")


if __name__ == "__main__":
    main()
