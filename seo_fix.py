import os, re
from datetime import date

DOMAIN = "https://www.aura-vibez.com"
SKIP_DIRS = {"node_modules", ".git", "admin", "js", "css", "assets", "images", "video", "realtime-images"}
PRIVATE = {"order-history.html", "seed.html", "splash.html", "wardrobe-hero.html"}  # sitemap la varaadhu

DESC = {
    "index.html": "Shop women's kurta sets, dresses, sarees, night suits and jumpsuits online at AURA. Made-to-order fit, free shipping over ₹999, easy 7-day returns across India.",
    "shop.html": "Browse AURA's full collection of kurta sets, maxi dresses, office wear, college wear, jumpsuits and night suits. Free shipping over ₹999 across India.",
    "newcollections.html": "Discover the latest AURA arrivals: new kurta sets, dresses and trending styles for every occasion. Shop now with easy 7-day returns.",
    "contact.html": "Contact AURA for order help, sizing advice and styling support. Call +91 95145 09053 or message us. We reply Mon-Sat, 10 AM to 7 PM.",
    "faq.html": "Answers about AURA delivery, shipping, returns, exchanges, payment methods and sizing for women's kurta sets and dresses.",
    "shipping.html": "AURA shipping information: orders dispatch in 24-48 hours, delivery in 3-7 working days, free shipping across India over ₹999.",
    "returns.html": "AURA returns and exchange policy: easy 7-day returns on unworn items with original tags. Learn how to raise a return.",
    "size-guide.html": "AURA size guide with chest, waist and hip measurements for kurta sets, dresses and tops. Find your perfect fit.",
    "trackorder.html": "Track your AURA order status and delivery updates with your order details.",
    "privacy-policy.html": "Read how AURA collects, uses and protects your personal information when you shop with us.",
    "terms.html": "AURA terms and conditions for shopping, orders, payments, shipping and returns.",
    "wishlist.html": "View and manage your saved AURA favourites. Shop your wishlist of kurta sets, dresses and more.",
    "product.html": "Shop this AURA style: premium women's wear with made-to-order fit, free shipping over ₹999 and easy 7-day returns.",
}
DEFAULT_DESC = "AURA - women's kurta sets, dresses, sarees and more. Free shipping over ₹999 across India."

ORG = '''<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Organization","name":"AURA","url":"%s/","logo":"%s/assets/logo.webp","telephone":"+91-95145-09053","sameAs":["https://facebook.com/auraclothing.vnr"]}
</script>''' % (DOMAIN, DOMAIN)

root = os.path.dirname(os.path.abspath(__file__))
urls = []

def title_of(html):
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else "AURA"

def fix_alt(html):
    def repl(m):
        tag = m.group(0)
        return re.sub(r'\balt(?!\s*=)(?=\s|/?>)', 'alt=""', tag)
    return re.sub(r"<img\b[^>]*>", repl, html, flags=re.I | re.S)

for folder, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for name in files:
        if not name.lower().endswith(".html"):
            continue
        path = os.path.join(folder, name)
        with open(path, "r", encoding="utf-8") as f:
            html = f.read()
        if "</head>" not in html.lower():
            continue

        page_url = DOMAIN + "/" if name == "index.html" else f"{DOMAIN}/{name}"
        title = title_of(html)
        add = []

        if not re.search(r'<meta\s+name=["\']description["\']', html, re.I):
            add.append(f'<meta name="description" content="{DESC.get(name, DEFAULT_DESC)}">')
        if 'rel="canonical"' not in html:
            add.append(f'<link rel="canonical" href="{page_url}">')
        if 'property="og:title"' not in html:
            d = DESC.get(name, DEFAULT_DESC)
            add += [
                f'<meta property="og:title" content="{title}">',
                f'<meta property="og:description" content="{d}">',
                f'<meta property="og:image" content="{DOMAIN}/assets/logo.webp">',
                f'<meta property="og:url" content="{page_url}">',
                '<meta property="og:type" content="website">',
            ]
        if name in PRIVATE and 'name="robots"' not in html:
            add.append('<meta name="robots" content="noindex, nofollow">')
        if name == "index.html" and "application/ld+json" not in html:
            add.append(ORG)

        if add:
            block = "  " + "\n  ".join(add) + "\n"
            i = html.lower().rfind("</head>")
            html = html[:i] + block + html[i:]

        html = fix_alt(html)

        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print("done:", os.path.relpath(path, root))

        if name not in PRIVATE:
            urls.append(page_url)

# sitemap.xml
today = date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in sorted(set(urls)):
    sm.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>")
sm.append("</urlset>")
with open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write("\n".join(sm))

# robots.txt
with open(os.path.join(root, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {DOMAIN}/sitemap.xml\n")

print("sitemap.xml + robots.txt created")