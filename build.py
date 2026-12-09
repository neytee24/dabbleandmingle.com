#!/usr/bin/env python3
"""Builds the Dabble & Mingle static site.

    python3 build.py

Reads:   data/products.json   (products, prices, links, group sizes, contact details)
         src/pages/*.html     (the words and layout for each page)
         src/partials/*       (shared pieces: footer, newsletter, forms)
Writes:  the finished pages (index.html, shop.html ...), sitemap.xml and robots.txt
         into this folder, ready to upload to GitHub. Vercel needs no build step.
"""
import datetime
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SITE = "https://dabbleandmingle.com"
DATA = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
PRODUCTS = [p for p in DATA["products"] if p["status"] != "hidden"]
TODAY = datetime.date.today()

NAV = [
    ("index.html", "Home"),
    ("shop.html", "Shop Experiences"),
    ("group-celebrations.html", "Group Celebrations"),
    ("corporate.html", "Corporate Experiences"),
    ("ideas.html", "Ideas & Inspiration"),
    ("our-story.html", "Our Story"),
    ("contact.html", "Contact"),
]

# file, title, meta description, indexable
PAGES = [
    ("index.html",
     "Dabble & Mingle | Sip and Paint & Craft Kits for Groups UK",
     "Sip and paint and craft kits for nights in, hen parties and team building, with everything included for every guest. Less planning, more mingling.",
     True),
    ("shop.html",
     "Sip and Paint Kits & Craft Kits for Adults UK | Dabble & Mingle",
     "Sip and paint kits and craft kits for adults, with everything included for every guest. Sip & Paint Night, Christmas bauble painting and more.",
     True),
    ("sip-and-paint-kit.html",
     "Sip and Paint Kit for Adults UK | Dabble & Mingle",
     "Our at-home sip and paint kit for 4, 6 or 8 guests, with a canvas, easel and brushes for everyone. From £42.99 with free UK delivery.",
     True),
    ("group-celebrations.html",
     "Hen Party Craft Kits & Celebration Kits UK | Dabble & Mingle",
     "Hen party craft kits and sip and paint kits for birthdays, baby showers and girls' weekends. Everything for every guest, delivered ready to host.",
     True),
    ("corporate.html",
     "Team Building Craft Kits for Work | Dabble & Mingle",
     "Team building craft kits for the office or remote teams, plus employee and client gifts. Every person gets their own box, ready to open together.",
     True),
    ("ideas.html",
     "Ideas & Inspiration | Party, Craft & Team Activity Ideas | Dabble & Mingle",
     "Ideas and inspiration for hen parties, creative nights in, craft projects and team activities from Dabble & Mingle.",
     True),
    ("our-story.html",
     "Our Story | Dabble & Mingle",
     "Dabble & Mingle makes hosting effortless with beautifully curated experience boxes that bring people together around one table. Meet the London brand behind the boxes.",
     True),
    ("contact.html",
     "Contact Dabble & Mingle",
     "Get in touch with Dabble & Mingle about a product, a group celebration or a corporate experience.",
     True),
    ("privacy.html", "Privacy Policy | Dabble & Mingle",
     "How Dabble & Mingle collects and uses your information when you visit this website, send an enquiry or join the mailing list.", True),
    ("thank-you.html", "Thank you | Dabble & Mingle",
     "Thank you for getting in touch with Dabble & Mingle.", False),
    ("404.html", "Page not found | Dabble & Mingle",
     "Sorry, we could not find that page.", False),
]


def esc(s):
    return html.escape(s, quote=True)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


LOGO = read("src/partials/logo-mark.svg.txt")


def home_link(page):
    return "" if page == "index.html" else "index.html"


# ---------- product rendering ----------

def price_line(p):
    if p.get("price"):
        size = f' <span>{esc(p["sizes"])}</span>' if p.get("sizes") else ""
        return f'<p class="price">From &pound;{esc(p["price"])}{size}</p>'
    return '<p class="price">Launching soon <span>Join the list to hear first</span></p>'


def button(p, page):
    if p["status"] == "live" and p.get("url"):
        return (f'<a class="btn btn-primary" href="{esc(p["url"])}" target="_blank" '
                f'rel="noopener noreferrer">View on Etsy</a>')
    return f'<a class="btn btn-outline" href="{home_link(page)}#newsletter">Notify me</a>'


import os
SHOW_PH = bool(os.environ.get("SHOW_PLACEHOLDERS"))
PLACEHOLDERS = []


def strip_hidden(text):
    """Removes <!--hide-->...<!--/hide--> blocks (unfinished content) unless SHOW_PLACEHOLDERS=1."""
    if SHOW_PH:
        return text
    return re.sub(r"<!--hide-->.*?<!--/hide-->", "", text, flags=re.S)


def val(s, label=""):
    """Escapes text; shows [[TODO: ...]] values as a visible placeholder."""
    m = re.match(r"\[\[TODO: (.+)\]\]$", s or "")
    if m:
        if not SHOW_PH:
            return ""
        PLACEHOLDERS.append(m.group(1))
        return f'<span class="ph">Placeholder: {esc(m.group(1))}</span>'
    return esc(s)


def facts(p):
    rows = [("What you will do", p.get("involves")), ("Group size", p.get("groupText"))]
    items = "".join(f"<div><dt>{k}</dt><dd>{val(v)}</dd></div>" for k, v in rows if v and (SHOW_PH or not v.startswith("[[TODO")))
    return f'<dl class="facts">{items}</dl>'


def card(p, page, detail):
    media = (f'<div class="card-media"><img src="{p["image"]}" width="{p["width"]}" '
             f'height="{p["height"]}" alt="{esc(p["alt"])}" loading="lazy" decoding="async" '
             f'style="object-position:{p["focus"]}"></div>')
    contents = ""
    if detail:
        if p.get("contents"):
            lis = "".join(f"<li>{esc(c)}</li>" for c in p["contents"])
            contents = f'<p class="mini">What is included</p><ul class="ticks">{lis}</ul>'
        contents = facts(p) + contents
    buy = ""
    if detail and p["status"] == "live":
        buy = '<p class="buy-note">Order through our Etsy shop. Choose your group size on the listing.</p>'
    name = esc(p["name"])
    more = ""
    if p.get("page"):
        media = f'<a href="{esc(p["page"])}" tabindex="-1" aria-hidden="true">{media}</a>'
        name = f'<a href="{esc(p["page"])}">{name}</a>'
        more = f'<p class="more-link"><a class="text-link" href="{esc(p["page"])}">See the full kit details</a></p>'
    return (f'<article class="card product">{media}<div class="card-body">'
            f'<span class="tag">{esc(p["tag"])}</span><h3>{name}</h3>'
            f'<p>{esc(p["short"])}</p>{contents}{price_line(p)}{buy}{button(p, page)}{more}</div></article>')


def cards(items, page, detail):
    return "\n".join(card(p, page, detail) for p in items)


def reviews():
    rv = json.loads(read("data/reviews.json"))["reviews"]
    def one(r, hidden):
        h = ' aria-hidden="true"' if hidden else ""
        tab = ' tabindex="-1"' if hidden else ""
        return (f'<figure class="rv"{h}><div class="stars" aria-hidden="true">&#9733;&#9733;&#9733;&#9733;&#9733;</div>'
                f'<blockquote>&ldquo;{esc(r["text"])}&rdquo;</blockquote>'
                f'<figcaption><strong>{esc(r["name"])}</strong> &middot; {esc(r["item"])}<br><span>{esc(r["date"])}</span></figcaption></figure>')
    first = "".join(one(r, False) for r in rv)
    dup = "".join(one(r, True) for r in rv)
    return f'<div class="rv-track">{first}{dup}</div>'


def footer_products(page):
    out = []
    for p in PRODUCTS:
        if p["status"] == "live" and p.get("page"):
            out.append(f'        <li><a href="{esc(p["page"])}">{esc(p["name"])}</a></li>')
        elif p["status"] == "live" and p.get("url"):
            out.append(f'        <li><a href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{esc(p["name"])}</a></li>')
        elif p["status"] == "coming-soon":
            out.append(f'        <li><a href="{home_link(page)}#newsletter">{esc(p["name"])} (coming soon)</a></li>')
    return "\n".join(out)


def group_sizes():
    out = []
    for g in DATA["groupSizes"]:
        label = f'From &pound;{esc(str(g["price"]))}' if g.get("price") else "Price on enquiry"
        out.append(f'<div class="size"><strong>{g["guests"]}</strong><span>guests</span><span>{label}</span></div>')
    return "\n".join(out)


def activity_options():
    opts = []
    for p in PRODUCTS:
        if p["status"] == "live":
            opts.append(f'<option>{esc(p["name"])}</option>')
        elif p["status"] == "coming-soon":
            opts.append(f'<option>{esc(p["name"])} (coming soon)</option>')
    opts.append("<option>Not sure yet</option>")
    return "".join(opts)


# ---------- ideas and inspiration ----------

CATEGORIES = [
    ("hen-parties", "Hen Parties & Celebrations",
     "Hen party inspiration, birthday activities, baby shower ideas, girls' weekends and creative group celebrations.",
     "Planning a celebration?", "See group celebrations", "group-celebrations.html"),
    ("creative-nights-in", "Creative Nights In",
     "Girls' nights in, at-home creative activities, sip and paint evenings and things to enjoy with friends.",
     "Ready for your own creative night in?", "Shop experiences", "shop.html"),
    ("craft-diy", "Craft & DIY Inspiration",
     "Pressed flower crafts, beginner-friendly projects, seasonal crafts and creative inspiration for adults.",
     "Want everything in one box?", "Shop experiences", "shop.html"),
    ("corporate", "Corporate & Team Building",
     "Corporate team activities, office events, employee appreciation and remote or hybrid team ideas.",
     "Planning something for your team?", "Explore corporate experiences", "corporate.html"),
]
CAT = {c[0]: c for c in CATEGORIES}
ARTICLES = [a for a in json.loads(read("data/articles.json"))["articles"]]
LIVE_ARTICLES = sorted([a for a in ARTICLES if a.get("status", "published") == "published"],
                       key=lambda a: a["date"], reverse=True)


def art_url(a):
    return f'ideas-{a["slug"]}.html'


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def art_card(a, featured=False):
    cat = CAT[a["category"]][1]
    cls = "card art-card featured" if featured else "card art-card"
    return (f'<article class="{cls}" data-cat="{a["category"]}"><a class="card-media" href="{art_url(a)}" tabindex="-1" aria-hidden="true">'
            f'<img src="{a["image"]}" width="{a["width"]}" height="{a["height"]}" alt="" loading="lazy" decoding="async"></a>'
            f'<div class="card-body"><span class="tag">{esc(cat)}</span>'
            f'<h3><a href="{art_url(a)}">{esc(a["title"])}</a></h3>'
            f'<p>{esc(a["description"])}</p>'
            f'<p class="meta"><time datetime="{a["date"]}">{nice_date(a["date"])}</time></p>'
            f'<a class="text-link read" href="{art_url(a)}">Read the article</a></div></article>')


def ideas_featured():
    if not LIVE_ARTICLES:
        return ""
    f = next((a for a in LIVE_ARTICLES if a.get("featured")), LIVE_ARTICLES[0])
    return f'<section class="section" id="featured"><div class="wrap"><div class="sec-head"><span class="eyebrow">Featured</span></div>{art_card(f, True)}</div></section>'


def ideas_grid():
    if not LIVE_ARTICLES:
        return ('<div class="empty"><h3>Our first articles are on the way</h3>'
                '<p>We are putting together ideas for celebrations, creative nights in, craft projects and team activities. '
                'Join the mailing list and you will be the first to know when they arrive.</p>'
                '<a class="btn btn-primary" href="#newsletter">Join the mailing list</a></div>')
    filters = ['<button type="button" class="filter is-active" data-filter="all" aria-pressed="true">All</button>']
    used = {a["category"] for a in LIVE_ARTICLES}
    for slug, name, *_ in CATEGORIES:
        if slug in used:
            filters.append(f'<button type="button" class="filter" data-filter="{slug}" aria-pressed="false">{esc(name)}</button>')
    cards = "\n".join(art_card(a) for a in LIVE_ARTICLES)
    return f'<div class="filters" role="group" aria-label="Filter articles by category">{"".join(filters)}</div><div class="grid grid-3" id="art-grid">{cards}</div>'


def category_cards():
    out = []
    for slug, name, blurb, *_ in CATEGORIES:
        out.append(f'<div class="occasion"><h3>{esc(name)}</h3><p>{esc(blurb)}</p></div>')
    return "\n".join(out)


def article_page(a):
    """Returns (page_html_body, title, description)."""
    slug, cname, _b, cta_h, cta_l, cta_href = CAT[a["category"]]
    body = read(f"src/articles/{a['slug']}.html")
    cta = a.get("cta") or {"heading": cta_h, "text": "Everything for every guest, in one box. Orders are through our Etsy shop." if cta_href == "shop.html" else "Tell us about your event and we will help you put it together.",
                           "label": cta_l, "href": cta_href}
    rel_slugs = a.get("related") or [x["slug"] for x in LIVE_ARTICLES if x["category"] == a["category"] and x["slug"] != a["slug"]]
    rel = [x for x in LIVE_ARTICLES if x["slug"] in rel_slugs and x["slug"] != a["slug"]][:3]
    related = ""
    if rel:
        related = ('<section class="section section-alt" id="related"><div class="wrap"><div class="sec-head"><h2>Related articles</h2></div>'
                   f'<div class="grid grid-3">{"".join(art_card(x) for x in rel)}</div></div></section>')
    return f'''<article>
<header class="plain-hero art-head"><div class="wrap">
  <p class="crumbs"><a href="ideas.html">Ideas &amp; Inspiration</a> &rsaquo; <a href="ideas.html#articles">{esc(cname)}</a></p>
  <span class="eyebrow">{esc(cname)}</span>
  <h1>{esc(a["title"])}</h1>
  <p class="lead">{esc(a["intro"])}</p>
  <p class="meta"><time datetime="{a["date"]}">{nice_date(a["date"])}</time></p>
</div></header>
<div class="wrap art-wrap">
  <figure class="art-hero"><img src="{a["image"]}" width="{a["width"]}" height="{a["height"]}" fetchpriority="high" alt="{esc(a["alt"])}"></figure>
  <div class="prose art-body">
{body}
  </div>
  <aside class="art-cta"><h2>{esc(cta["heading"])}</h2><p>{esc(cta["text"])}</p>
    <div class="btns"><a class="btn btn-primary" href="{esc(cta["href"])}">{esc(cta["label"])}</a><a class="btn btn-outline" href="ideas.html">More ideas</a></div></aside>
</div>
</article>
{related}'''


# ---------- structured data ----------

def breadcrumb(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{SITE}/{path}"}]}


ORG = {
    "@type": "Organization", "@id": SITE + "/#organization",
    "name": "Dabble & Mingle", "url": SITE + "/",
    "logo": SITE + "/images/logo.png",
    "slogan": "Bringing people together, one box at a time.",
    "email": DATA["email"],
    "address": {"@type": "PostalAddress", "addressLocality": "London", "addressCountry": "GB"},
    "sameAs": [DATA["etsyShop"], DATA["tiktok"]],
}


def jsonld(page):
    graph = []
    if page == "index.html":
        graph += [ORG, {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
                        "name": "Dabble & Mingle", "inLanguage": "en-GB",
                        "publisher": {"@id": SITE + "/#organization"}}]
    elif page == "shop.html":
        graph.append(breadcrumb("Shop Experiences", page))
        items = []
        for i, p in enumerate([p for p in PRODUCTS if p["status"] == "live" and p.get("price")], 1):
            items.append({"@type": "ListItem", "position": i, "item": {
                "@type": "Product", "name": p["name"], "description": p["short"],
                "image": f'{SITE}/{p["image"]}',
                "brand": {"@type": "Brand", "name": "Dabble & Mingle"},
                "offers": {"@type": "Offer", "url": p["url"], "priceCurrency": "GBP",
                           "price": p["price"], "availability": "https://schema.org/InStock"}}})
        graph.append({"@type": "ItemList", "itemListElement": items})
    elif page == "sip-and-paint-kit.html":
        p = next(x for x in PRODUCTS if x["id"] == "sip-and-paint-night")
        graph += [{"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Shop Experiences", "item": SITE + "/shop.html"},
            {"@type": "ListItem", "position": 3, "name": p["name"], "item": f"{SITE}/{page}"}]}, {
            "@type": "Product", "name": "Sip & Paint Night Kit",
            "description": "An at-home sip and paint kit for 4, 6 or 8 guests, with a canvas, mini easel, palette and brushes for everyone, plus paints, a table cover, Mingle Cards and a playlist.",
            "image": [f'{SITE}/{p["image"]}', f"{SITE}/images/at-home-sip-and-paint-box.webp"],
            "brand": {"@type": "Brand", "name": "Dabble & Mingle"},
            "offers": {"@type": "AggregateOffer", "priceCurrency": "GBP", "lowPrice": "42.99",
                       "highPrice": "76.99", "offerCount": 6, "availability": "https://schema.org/InStock",
                       "url": p["url"]}}]
    elif page == "group-celebrations.html":
        graph += [breadcrumb("Group Celebrations", page), {
            "@type": "Service", "name": "Group celebration activity boxes",
            "serviceType": "DIY party and group activity packages",
            "description": "Complete craft and activity packages for hen parties, birthdays, baby showers, girls' weekends and private celebrations.",
            "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "United Kingdom"}}]
    elif page == "corporate.html":
        graph += [breadcrumb("Corporate Experiences", page), {
            "@type": "Service", "name": "Corporate team-building activity boxes",
            "serviceType": "Team-building experiences and corporate gifting",
            "description": "Creative team-building activity boxes, employee appreciation gifts and client gifting.",
            "provider": {"@id": SITE + "/#organization"}, "areaServed": {"@type": "Country", "name": "United Kingdom"}}]
    elif page == "ideas.html":
        graph.append(breadcrumb("Ideas & Inspiration", page))
    elif page in ("our-story.html", "contact.html"):
        name = "Our Story" if page == "our-story.html" else "Contact"
        graph.append(breadcrumb(name, page))
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


# ---------- layout pieces ----------

def art_ld(a):
    url = f"{SITE}/{art_url(a)}"
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "headline": a["title"], "description": a["description"],
         "image": f'{SITE}/{a["image"]}', "datePublished": a["date"], "inLanguage": "en-GB",
         "mainEntityOfPage": url, "author": {"@id": SITE + "/#organization"}, "publisher": {"@id": SITE + "/#organization"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Ideas & Inspiration", "item": SITE + "/ideas.html"},
            {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}]}, ensure_ascii=False)


def header(page):
    cur = ' aria-current="page"'
    links = "".join(
        '<a href="%s"%s>%s</a>' % (href, cur if href == page else "", label) for href, label in NAV)
    mobile = links
    return f'''<header class="site-header">
  <div class="nav-row">
    <a class="logo" href="index.html" aria-label="Dabble &amp; Mingle home">{LOGO}<span>Dabble <em>&amp;</em> Mingle</span></a>
    <nav class="primary-nav" aria-label="Main">{links}</nav>
    <div class="nav-tools">
      <a class="icon-btn" href="{DATA['etsyShop']}" target="_blank" rel="noopener noreferrer" aria-label="Shop on Etsy">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 8h12l-1 12H7L6 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>
      </a>
      <button class="icon-btn burger" id="burger" aria-label="Menu" aria-expanded="false" aria-controls="mobile-panel">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
  <nav class="mobile-panel" id="mobile-panel" aria-label="Mobile">{mobile}</nav>
</header>'''


def resolve(text, page):
    """Fills in {{tokens}} in a page or partial."""
    simple = {
        "email": DATA["email"], "etsy_shop": DATA["etsyShop"], "etsy_reviews": DATA["etsyReviews"],
        "tiktok": DATA["tiktok"], "year": str(TODAY.year), "today": f"{TODAY.day} {TODAY.strftime('%B %Y')}", "home_link": home_link(page),
        "logo_mark": LOGO,
    }
    lazy = {
        "products:featured": lambda: cards([p for p in PRODUCTS if p.get("featured")], page, False),
        "products:live": lambda: cards([p for p in PRODUCTS if p["status"] == "live"], page, True),
        "products:soon": lambda: cards([p for p in PRODUCTS if p["status"] == "coming-soon"], page, True),
        "footer_products": lambda: footer_products(page),
        "group_sizes": group_sizes,
        "ideas:featured": ideas_featured, "ideas:grid": ideas_grid, "categories": category_cards,
        "reviews": reviews,
        "activity_options": activity_options,
        "newsletter": lambda: resolve(read("src/partials/newsletter.html"), page),
        "form:group": lambda: resolve(read("src/partials/form-group.html"), page),
        "form:corporate": lambda: resolve(read("src/partials/form-corporate.html"), page),
        "form:contact": lambda: resolve(read("src/partials/form-contact.html"), page),
        "footer": lambda: resolve(read("src/partials/footer.html"), page),
    }

    def sub(m):
        key = m.group(1)
        if key in simple:
            return simple[key]
        if key in lazy:
            return lazy[key]()
        return m.group(0)

    # repeat so tokens inside partials are resolved too
    for _ in range(3):
        new = re.sub(r"\{\{([a-z_:]+)\}\}", sub, text)
        if new == text:
            break
        text = new
    return text


def build():
    layout = read("src/layout.html")
    built = []
    extra = [(art_url(a), f'{a["title"]} | Dabble & Mingle', a["description"], True, a) for a in ARTICLES]
    pagelist = [(f, t, d, i, None) for f, t, d, i in PAGES] + extra
    for fname, title, desc, index, art in pagelist:
        if art:
            index = art.get("status", "published") == "published"
            body = article_page(art)
        else:
            body = strip_hidden(read(f"src/pages/{fname}"))
        head_extra = ""
        m = re.search(r"<!--hero-preload:(.+?)-->", body)
        if m:
            head_extra = f'<link rel="preload" as="image" href="{m.group(1)}" fetchpriority="high">'
            body = body.replace(m.group(0), "")
        canonical = SITE + "/" if fname == "index.html" else f"{SITE}/{fname}"
        page_html = layout
        values = {
            "title": esc(title), "description": esc(desc), "canonical": canonical,
            "robots": "" if index else '<meta name="robots" content="noindex">',
            "head_extra": head_extra, "jsonld": jsonld(fname) if not art else art_ld(art),
            "header": header(fname), "content": resolve(body, fname),
            "footer": resolve("{{footer}}", fname),
        }
        for k, v in values.items():
            page_html = page_html.replace("{{" + k + "}}", v)
        (ROOT / fname).write_text(page_html, encoding="utf-8")
        built.append((fname, index))
        print("built", fname)

    urls = "".join(
        f"  <url><loc>{SITE + '/' if f == 'index.html' else SITE + '/' + f}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n"
        for f, idx in built if idx)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print("built sitemap.xml and robots.txt")
    print("placeholders on site:", len(set(PLACEHOLDERS)), sorted(set(PLACEHOLDERS)))


if __name__ == "__main__":
    build()
