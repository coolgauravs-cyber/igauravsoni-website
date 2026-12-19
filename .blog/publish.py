#!/usr/bin/env python3
"""Publish a new weekly post to igauravsoni.com.

Usage:  python3 .blog/publish.py .blog/posts/<slug>.json
Run from the repo root. The JSON spec fields:
  slug         url slug, lowercase-hyphens (page goes to /perspectives/<slug>/)
  title        SEO <title>, max ~60 chars, complete (never cut mid-sentence)
  h1           on-page headline (can be longer)
  description  meta description, 140-160 chars
  summary      1-2 sentence direct answer shown in the Summary box (AEO: answer first)
  date         YYYY-MM-DD publish date
  sections     [{"h": "Heading", "html": "<p>..</p>"}]  (h2 sections, TOC built automatically)
  faqs         [{"q": "...", "a": "..."}]  3-5 items, plain text answers
  sources      [{"title": "...", "url": "https://..."}]
  related      ["/learn/what-is-geo/", ...]  internal links for "Keep reading"
  tags         ["AI Mode", ...]  optional, used as keywords/about
Updates: the post page, Perspectives index, home page Articles row, sitemap.xml, feed.xml, llms.txt.
"""
import json, re, sys, html, datetime, os

SITE = "https://igauravsoni.com"
TEMPLATE = "perspectives/website-traffic-declining-rankings-unchanged/index.html"
e = lambda s: html.escape(s, quote=True).replace("&#x27;", "&#x27;")


def title_of(path):
    f = path.strip("/") + "/index.html"
    s = open(f).read()
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    return html.unescape(re.sub("<[^>]+>", "", m.group(1)).strip()) if m else path


def main(spec_path):
    p = json.load(open(spec_path))
    slug, date = p["slug"], p["date"]
    assert re.fullmatch(r"[a-z0-9-]+", slug), "bad slug"
    assert len(p["title"]) <= 65, "title too long: %d" % len(p["title"])
    url = f"{SITE}/perspectives/{slug}/"
    d = datetime.date.fromisoformat(date)
    pretty = f"{d.day} {d.strftime('%B %Y')}"
    words = len(re.sub("<[^>]+>", " ", p["summary"] + " ".join(s["html"] for s in p["sections"])).split())
    mins = max(3, round(words / 220))

    tpl = open(TEMPLATE).read()
    head = tpl[: tpl.index("<title>")]
    after_head = tpl[tpl.index("<link rel=\"icon\""): tpl.index("<script type=\"application/ld+json\">")]
    ld_old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', tpl, re.S).group(1))
    person = next(x for x in ld_old["@graph"] if x["@type"] == "Person")
    website = next(x for x in ld_old["@graph"] if x["@type"] == "WebSite")
    header = tpl[tpl.index("<body>"): tpl.index("<main id=\"main\">")]
    footer = tpl[tpl.index("</main>"):]
    footer = re.sub(r'Last updated <time datetime="[^"]*">[^<]*</time>', f'Last updated <time datetime="{date}">{date}</time>', footer)

    graph = [person, website, {
        "@type": "BlogPosting", "@id": url + "#article", "headline": p["h1"], "description": p["description"],
        "url": url, "mainEntityOfPage": url, "datePublished": f"{date}T09:00:00+05:30", "dateModified": f"{date}T09:00:00+05:30",
        "author": {"@id": f"{SITE}/#person"}, "publisher": {"@id": f"{SITE}/#person"}, "wordCount": words,
        "image": f"{SITE}/assets/og.png", "inLanguage": "en", "isPartOf": {"@id": f"{SITE}/#website"},
        "articleSection": "Blog", "keywords": ", ".join(p.get("tags", [])),
        "citation": [s["url"] for s in p.get("sources", [])]},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in p["faqs"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Perspectives", "item": SITE + "/perspectives/"},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url}]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")

    T, D = e(p["title"]), e(p["description"])
    meta = (f'<title>{T}</title>\n<meta name="description" content="{D}">\n<link rel="canonical" href="{url}">\n'
            '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">\n'
            '<meta name="author" content="Gaurav Soni">\n<meta name="theme-color" content="#0b1530">\n'
            '<meta property="og:type" content="article">\n<meta property="og:site_name" content="Gaurav Soni">\n'
            f'<meta property="og:title" content="{T}">\n<meta property="og:description" content="{D}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE}/assets/og.png">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            '<meta property="og:locale" content="en_IN">\n'
            f'<meta property="article:published_time" content="{date}T09:00:00+05:30">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{T}">\n<meta name="twitter:description" content="{D}">\n'
            f'<meta name="twitter:image" content="{SITE}/assets/og.png">\n')

    toc = "".join(f'<li><a href="#s{i+1}">{e(s["h"])}</a></li>' for i, s in enumerate(p["sections"]))
    toc += '<li><a href="#faq">Frequently asked questions</a></li>'
    body = "".join(f'<h2 id="s{i+1}">{e(s["h"])}</h2>{s["html"]}' for i, s in enumerate(p["sections"]))
    faq = ('<section class="faq" id="faq" aria-labelledby="faq-h"><h2 id="faq-h">Frequently asked questions</h2>'
           + "".join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in p["faqs"]) + "</section>")
    src = ""
    if p.get("sources"):
        src = '<h2>Sources</h2><ul class="sources">' + "".join(
            f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["title"])}</a></li>' for s in p["sources"]) + "</ul>"
    rel = '<h2>Keep reading</h2><ul>' + "".join(f'<li><a href="{r}">{e(title_of(r))}</a></li>' for r in p.get("related", [])) + "</ul>"
    author = ('<aside class="author-box"><picture class="author-photo"><source srcset="/assets/img/gaurav-soni-headshot-160.webp 160w, /assets/img/gaurav-soni-headshot.webp 480w" sizes="110px" type="image/webp"><img src="/assets/img/gaurav-soni-headshot.jpg" srcset="/assets/img/gaurav-soni-headshot-160.jpg 160w, /assets/img/gaurav-soni-headshot.jpg 480w" sizes="110px" alt="Gaurav Soni" width="480" height="480" loading="lazy" decoding="async"></picture>'
              '<div><strong>Gaurav Soni</strong> is an SEO, AEO and GEO strategist from Ahmedabad with 15+ years in search. He explains AI search on <a href="https://www.youtube.com/@GauravSoni" rel="me noopener">YouTube</a> and <a href="https://www.linkedin.com/in/igauravsoni/" rel="me noopener">LinkedIn</a>. Have a question? <a href="/contact/">Ask here</a>.</div></aside>')

    page = (head + meta + after_head + f'<script type="application/ld+json">{ld}</script>\n</head>\n' + header +
            '<main id="main">\n\n<article class="wrap narrow prose">\n'
            f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/perspectives/">Perspectives</a> › Blog</nav>\n'
            f'<p class="eyebrow">Blog · {mins} min read</p>\n<h1>{e(p["h1"])}</h1>\n'
            f'<p class="byline">By <a href="/about/" rel="author">Gaurav Soni</a> · <time datetime="{date}">{pretty}</time></p>\n'
            f'<div class="answer-box tldr"><p class="eyebrow">Short answer</p><p>{e(p["summary"])}</p></div>\n'
            f'<nav class="toc" aria-label="On this page"><strong>On this page</strong><ol>{toc}</ol></nav>\n'
            + body + faq + src + author + rel + "\n</article>\n\n" + footer)
    os.makedirs(f"perspectives/{slug}", exist_ok=True)
    open(f"perspectives/{slug}/index.html", "w").write(page)

    card = (f'<a class="card" href="/perspectives/{slug}/"><span class="tag">Blog</span><h3>{e(p["h1"])}</h3>'
            f'<p>{e(p["description"])}</p><span class="more">Read →</span></a>')
    # Perspectives index: newest first in the Articles grid
    s = open("perspectives/index.html").read()
    if f'/perspectives/{slug}/"' not in s:
        s = s.replace('<p class="sub">Longer pieces, first published on LinkedIn.</p>',
                      '<p class="sub">Weekly blog posts and longer pieces on SEO and AI search.</p>', 1)
        anchor = '<p class="sub">Weekly blog posts and longer pieces on SEO and AI search.</p><div class="grid3">'
        assert anchor in s, "perspectives anchor missing"
        s = s.replace(anchor, anchor + card, 1)
        open("perspectives/index.html", "w").write(s)
    # Home page: newest article first, keep 3 cards in that row
    s = open("index.html").read()
    if f'/perspectives/{slug}/"' not in s:
        m = re.search(r'(<div class="grid3" style="margin-top:20px">)(.*?)(</div>)', s, re.S)
        cards = re.findall(r'<a class="card".*?</a>', m.group(2), re.S)
        s = s[: m.start()] + m.group(1) + card + "".join(cards[:2]) + m.group(3) + s[m.end():]
        open("index.html", "w").write(s)
    # sitemap
    s = open("sitemap.xml").read()
    if url not in s:
        s = re.sub(rf"(<url><loc>{SITE}/perspectives/</loc><lastmod>)[^<]*", rf"\g<1>{date}", s)
        s = re.sub(rf"(<url><loc>{SITE}/</loc><lastmod>)[^<]*", rf"\g<1>{date}", s)
        s = s.replace("</urlset>", f"  <url><loc>{url}</loc><lastmod>{date}</lastmod></url>\n</urlset>")
        open("sitemap.xml", "w").write(s)
    # feed
    s = open("feed.xml").read()
    if f"<guid>{url}</guid>" not in s:
        pub = d.strftime("%a, %d %b %Y") + " 09:00:00 +0530"
        item = (f"<item><title>{html.escape(p['h1'])}</title><link>{url}</link><guid>{url}</guid><pubDate>{pub}</pubDate>"
                f"<category>Blog</category><description>{html.escape(p['description'])}</description></item>")
        s = s.replace("<item>", item + "<item>", 1)
        open("feed.xml", "w").write(s)
    # llms.txt
    s = open("llms.txt").read()
    if url not in s:
        s = s.replace("## Articles\n", f"## Articles\n- [{p['h1']}]({url}): {p['description']}\n", 1)
        open("llms.txt", "w").write(s)
    print("published", url, words, "words")


if __name__ == "__main__":
    main(sys.argv[1])
