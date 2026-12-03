HOW TO ADD AN ARTICLE
1. Copy src/articles/_template.html to src/articles/your-article-slug.html and write the article body in it
   (headings use <h2> and <h3>, images use <figure>, links are ordinary <a> links).
2. Put the article image in images/ (webp, around 1600px wide).
3. Add an entry to data/articles.json (newest first):
   {"slug":"your-article-slug","title":"...","description":"One or two sentences for cards and Google.",
    "intro":"Short introduction shown above the article.","category":"creative-nights-in","date":"2027-01-15",
    "image":"images/your-image.webp","width":1600,"height":1067,"alt":"Describe the image","featured":false,
    "status":"published","related":[],
    "cta":{"heading":"...","text":"...","label":"Shop Sip & Paint Night","href":"shop.html"}}
   (cta is optional. If left out, a sensible one is used for the category.)
4. Run: python3 build.py   (or ask Claude to). The article page is created as ideas-your-article-slug.html,
   added to the Ideas & Inspiration page and to sitemap.xml.
