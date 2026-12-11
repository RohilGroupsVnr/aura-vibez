import os, re

DOMAIN = "https://www.aura-vibez.com"
SKIP_DIRS = {"node_modules", ".git", "admin", "css", "assets", "images", "video", "videos", "realtime-images", "functions"}
root = os.path.dirname(os.path.abspath(__file__))

def read(p):
    with open(p, "r", encoding="utf-8") as f: return f.read()
def write(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)

# ---------- 1. ?category=  ->  ?cat= ----------
CAT_MAP = {
    "dresses": "shop.html?cat=dresses",
    "new%20collection": "shop.html?cat=new-arrivals",
    "maxi%20dresses": "shop.html?cat=maxi-dresses",
    "view%20all%20products": "shop.html",
}
def fix_links(s):
    def r(m):
        return CAT_MAP.get(m.group(1).lower(), m.group(0))
    return re.sub(r'shop\.html\?category=([^"\'&#\s]+)', r, s)

# ---------- 2. apple touch icon ----------
ICON_TAG = '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">'
def make_icon():
    out = os.path.join(root, "assets", "apple-touch-icon.png")
    if os.path.exists(out): return
    try:
        from PIL import Image
        for n in ("favicon.png", "logo.png"):
            src = os.path.join(root, "assets", n)
            if os.path.exists(src):
                im = Image.open(src).convert("RGBA")
                bg = Image.new("RGBA", (180, 180), (255, 249, 240, 255))
                im.thumbnail((150, 150))
                bg.paste(im, ((180 - im.width) // 2, (180 - im.height) // 2), im)
                bg.convert("RGB").save(out)
                print("created assets/apple-touch-icon.png")
                return
        print("favicon.png illa, apple-touch-icon.png manual ah create pannunga")
    except ImportError:
        print("Pillow illa: pip install pillow  (illa icon manual ah create pannunga)")

# ---------- 3. empty headings (static only, id/class irukkura ah thodaadhu) ----------
def fix_headings(s):
    return re.sub(r"<h([1-6])\s*>\s*</h\1>", "", s, flags=re.I)

# ---------- 4. Organization schema ----------
ORG = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization",'
       '"name":"AURA","url":"%s/","logo":"%s/assets/logo.webp","telephone":"+91-95145-09053",'
       '"sameAs":["https://facebook.com/auraclothing.vnr"]}</script>') % (DOMAIN, DOMAIN)

# ---------- 5. product.html dynamic SEO ----------
P_START, P_END = "<!-- AURA-PRODUCT-SEO-START -->", "<!-- AURA-PRODUCT-SEO-END -->"
PRODUCT_JS = P_START + '''
<script type="module">
import { db, doc, getDoc } from "./js/firebase.js";
(async function () {
  try {
    var id = new URLSearchParams(location.search).get("id");
    if (!id) return;
    var s = await getDoc(doc(db, "products", id));
    if (!s.exists()) return;
    var p = s.data(), D = "__DOMAIN__";
    var name = p.name || "AURA Style";
    var price = Number(p.price) || 0;
    var ci = p.colorImages && Object.values(p.colorImages)[0];
    var img = (Array.isArray(p.images) && p.images[0]) || p.image || p.imageUrl || p.image1 || (ci && (ci.front || ci.back)) || "";
    var raw = String(p.description || p.desc || "").replace(/\\s+/g, " ").trim();
    var desc = (raw ? raw.slice(0, 120) + " " : "") + "Buy " + name + " at \\u20B9" + price +
               ". Made-to-order fit, free shipping over \\u20B9999, easy 7-day returns.";
    desc = desc.slice(0, 160);
    var url = D + location.pathname + "?id=" + encodeURIComponent(id);

    document.title = name + " | AURA";
    function meta(sel, attr, key, val) {
      var el = document.querySelector(sel);
      if (!el) { el = document.createElement("meta"); el.setAttribute(attr, key); document.head.appendChild(el); }
      el.setAttribute("content", val);
    }
    meta('meta[name="description"]', "name", "description", desc);
    meta('meta[property="og:title"]', "property", "og:title", name + " | AURA");
    meta('meta[property="og:description"]', "property", "og:description", desc);
    meta('meta[property="og:url"]', "property", "og:url", url);
    if (img) meta('meta[property="og:image"]', "property", "og:image", /^http/.test(img) ? img : D + "/" + img.replace(/^\\.?\\//, ""));
    var c = document.querySelector('link[rel="canonical"]');
    if (!c) { c = document.createElement("link"); c.rel = "canonical"; document.head.appendChild(c); }
    c.href = url;
    if (String(p.status || "active").toLowerCase() !== "active") meta('meta[name="robots"]', "name", "robots", "noindex");

    var ld = document.createElement("script");
    ld.type = "application/ld+json";
    ld.textContent = JSON.stringify({
      "@context": "https://schema.org", "@type": "Product", "name": name,
      "image": img ? [/^http/.test(img) ? img : D + "/" + img.replace(/^\\.?\\//, "")] : undefined,
      "description": desc, "brand": { "@type": "Brand", "name": "AURA" },
      "offers": { "@type": "Offer", "url": url, "priceCurrency": "INR", "price": String(price),
                  "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition" }
    });
    document.head.appendChild(ld);
  } catch (e) { console.warn("product seo:", e); }
})();
</script>
''' + P_END
PRODUCT_JS = PRODUCT_JS.replace("__DOMAIN__", DOMAIN)

# ---------- 6. shop.html category title / description ----------
S_START, S_END = "<!-- AURA-SHOP-TITLE-START -->", "<!-- AURA-SHOP-TITLE-END -->"
SHOP_JS = S_START + '''
<script>
(function () {
  var p = new URLSearchParams(location.search);
  var slug = p.get("type") || p.get("cat");
  if (!slug) return;
  var label = slug.replace(/-/g, " ").replace(/\\b\\w/g, function (c) { return c.toUpperCase(); });
  var title = label + " for Women | AURA";
  var desc = "Shop " + label + " online at AURA. Made-to-order fit, free shipping over \\u20B9999 and easy 7-day returns across India.";
  document.title = title;
  function set(sel, attr, key, val) {
    var el = document.querySelector(sel);
    if (!el) { el = document.createElement("meta"); el.setAttribute(attr, key); document.head.appendChild(el); }
    el.setAttribute("content", val);
  }
  set('meta[name="description"]', "name", "description", desc);
  set('meta[property="og:title"]', "property", "og:title", title);
  set('meta[property="og:description"]', "property", "og:description", desc);
})();
</script>
''' + S_END

def inject(html, start, end, block):
    html = re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\s*", "", html, flags=re.S)
    i = html.lower().rfind("</head>")
    return html if i == -1 else html[:i] + block + "\n" + html[i:]

# ---------- run ----------
make_icon()
changed = []
for folder, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for name in files:
        path = os.path.join(folder, name)
        low = name.lower()
        if not (low.endswith(".html") or (low.endswith(".js") and os.path.basename(folder) == "js")):
            continue
        old = read(path)
        s = fix_links(old)
        if low.endswith(".html"):
            if "</head>" in s.lower():
                if "apple-touch-icon" not in s:
                    i = s.lower().rfind("</head>"); s = s[:i] + "  " + ICON_TAG + "\n" + s[i:]
                if name == "index.html" and "application/ld+json" not in s:
                    i = s.lower().rfind("</head>"); s = s[:i] + "  " + ORG + "\n" + s[i:]
            s = fix_headings(s)
            if name == "product.html":
                s = re.sub(r'[ \t]*<link\s+rel=["\']canonical["\'][^>]*>\s*', "", s, flags=re.I)  # static canonical remove
                s = inject(s, P_START, P_END, PRODUCT_JS)
            if name == "shop.html":
                s = inject(s, S_START, S_END, SHOP_JS)
        if s != old:
            write(path, s); changed.append(os.path.relpath(path, root))

print("Updated:", len(changed))
for c in changed: print("  +", c)   