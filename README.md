# Dabble & Mingle website

Plain static site. No framework, no build step needed on Vercel.

## Deploy
Upload everything in this folder to the GitHub repo (replace the old index.html). Vercel redeploys automatically. DNS is untouched.

## Edit products, prices and links
Open `data/products.json`. Change a price, an Etsy link, a status (live / coming-soon / hidden) or add a product.
Group sizes and prices are in the same file (`groupSizes`; set `price` to a number to show "From £x").
Then run `python3 build.py` (or ask Claude) to regenerate the pages.

## Edit wording
Each page's words are in `src/pages/*.html`. Shared footer, newsletter and forms are in `src/partials/`. Styles are in `assets/styles.css`. Run `python3 build.py` afterwards.

## Enquiry forms
Forms send to hello@dabbleandmingle.com through FormSubmit (formsubmit.co). The first submission triggers an activation email to that address: click the link in it once, then send a test.
