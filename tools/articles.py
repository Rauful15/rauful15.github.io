# -*- coding: utf-8 -*-
"""
articles.py  —  the one file to edit when a new article is published.

Add a new dictionary to the ARTICLES list, drop the article's photo into
images/, then run:

    python3 tools/build_articles.py

That writes images/share/<slug>.jpg (the social card) and
articles/<slug>.html (the landing page), and prints a ready-to-paste
card for the Articles & Essays section of index.html.

Field notes
-----------
slug      : becomes articles/<slug>.html — lowercase, hyphens, no spaces
title     : the article's headline, exactly as published
outlet    : publication name, shown in the chip on the card
url       : the live article on the publisher's site
image     : path to the article photo, relative to the repo root
date      : as you want it displayed, or "" to hide it
deck      : one sentence under the headline on the landing page
excerpt   : two or three sentences, your own summary (not the publisher's text)
lang      : "en" or "bn" — "bn" switches the card and page to Bengali type
focus     : optional 0.0–1.0, which part of the photo to keep when cropping
            to 1200x630 (0 = top, 0.45 = default, 1 = bottom)
"""

SITE = "https://rauful15.github.io"

AUTHOR = {
    "name_en": "Dr. Rauful Alam",
    "name_bn": "ড. রউফুল আলম",
    "role_en": "Drug Discovery Scientist",
    "role_bn": "ড্রাগ ডিসকভারি সায়েন্টিস্ট",
    "photo": "images/Photo_RA.jpg",
    "domain": "rauful15.github.io",
}

ARTICLES = [
    {
        "slug": "bangladesh-needs-chemists-to-make-more-drug-ingredients",
        "title": "Bangladesh needs chemists to make more drug ingredients",
        "outlet": "Industry Insider",
        "url": "https://www.industryinsiderbd.com/article/bangladesh-needs-chemists-to-make-more-drug-ingredients",
        "image": "images/api-chemists.jpg",
        "date": "",
        "lang": "en",
        "deck": "Making active pharmaceutical ingredients at home is less a factory problem than a chemistry problem.",
        "excerpt": (
            "Around 90 percent of the active pharmaceutical ingredients used by Bangladesh's "
            "pharmaceutical industry are imported. Building the capacity to make them here needs "
            "more than plants and policy: it needs synthetic and process chemists, trained in route "
            "design, impurity control and scale-up. That workforce has not yet been built, and it is "
            "the constraint that will decide how far the industry can move upstream."
        ),
    },
    {
        "slug": "fixing-bottlenecks-to-a-5b-pharma-export-goal",
        "title": "Fixing bottlenecks to a $5b pharma export goal",
        "outlet": "The Daily Star",
        "url": "https://www.thedailystar.net/business/column/news/fixing-bottlenecks-5b-pharma-export-goal-4371401",
        "image": "images/pharma-quality-assurance.jpg",
        "date": "December 27, 2026",
        "lang": "en",
        "deck": "Record exports, a stalled API park, and reference standards that arrive months late.",
        "excerpt": (
            "Bangladesh's pharmaceutical industry meets almost all of domestic demand and exports to "
            "more than 150 countries, and a $5 billion export target is now on the table. Reaching it "
            "would take sustained growth of a kind the sector has not seen. The obstacles are "
            "concrete: imported raw materials, an API park still waiting on gas, and impurity "
            "reference standards that take weeks or months to bring in."
        ),
    },
    {
        "slug": "dengue-antiviral-bangla",
        "title": "ডেঙ্গুর বিরুদ্ধে এক সম্ভাবনাময় অ্যান্টিভাইরাল ওষুধ",
        "outlet": "বিজ্ঞানচিন্তা",
        "outlet_note": "প্রথম আলোর বিজ্ঞানচিন্তায় প্রকাশিত",
        "url": "https://www.bigganchinta.com/biology/j0ymq83eac",
        "image": "images/dengue-antiviral-bangla.jpg",
        "focus": 0.0,
        "date": "২০ অক্টোবর, ২০২৬",
        "lang": "bn",
        "deck": "ডেঙ্গুর বিরুদ্ধে অনুমোদিত কোনো অ্যান্টিভাইরাল ওষুধ আজও নেই।",
        "excerpt": (
            "বেলজিয়ামের কেইউ লুভেন বিশ্ববিদ্যালয়ে আবিষ্কৃত মোসনোডেনভির একটি প্যান-সেরোটাইপ "
            "অ্যান্টিভাইরাল; ডেঙ্গুর চারটি সেরোটাইপের বিরুদ্ধেই এটি কার্যকর। প্রাথমিক ট্রায়ালে "
            "উল্লেখযোগ্য বিষাক্ততা দেখা যায়নি, কিন্তু বাণিজ্যিক হিসাব-নিকাশে পরবর্তী ধাপগুলো থেমে "
            "আছে। এই ওষুধের ট্রায়ালে বাংলাদেশ কেন এগিয়ে আসতে পারে, তারই ব্যাখ্যা।"
        ),
        "cta": "বিজ্ঞানচিন্তায় পুরো লেখাটি পড়ুন",
    },
    {
        "slug": "a-pill-for-the-fever",
        "title": "A pill for the fever",
        "outlet": "Industry Insider",
        "url": "https://www.industryinsiderbd.com/article/a-pill-for-the-fever",
        "image": "images/dengue-pill-wide.jpg",
        "date": "September 27, 2026",
        "lang": "en",
        "deck": "Could a dengue antiviral help Bangladesh enter clinical drug development?",
        "excerpt": (
            "An antiviral that works against dengue exists, has cleared early human trials, and has "
            "been set aside for commercial reasons. Bangladesh has every reason to want it and a "
            "patient population that would make the trial meaningful. Running that trial would also "
            "build something the country has never had: experience of clinical drug development from "
            "the inside."
        ),
    },
    {
        "slug": "is-bangladesh-ready-for-drug-discovery",
        "title": "Is Bangladesh ready for drug discovery?",
        "outlet": "Industry Insider",
        "url": "https://www.industryinsiderbd.com/article/is-bangladesh-ready-for-drug-discovery",
        "image": "images/drug-discovery-lab.jpg",
        "date": "February 08, 2026",
        "lang": "en",
        "deck": "Manufacturing medicines well and discovering them are two different disciplines.",
        "excerpt": (
            "Bangladesh manufactures generic medicines at a standard that serves 150 countries. "
            "Discovery is a different discipline, resting on synthetic chemists, research "
            "infrastructure and an industry–academia pipeline that the country has yet to build. "
            "What it would actually take, and where the first investments should go."
        ),
    },
]
