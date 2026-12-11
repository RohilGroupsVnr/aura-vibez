import os, re, json

DOMAIN = "https://www.aura-vibez.com"
SHOP_PATH = "/user/shop.html"      # sheet la irukkura live path. Live URL vera na maathunga

# Sheet padi products IRUKKURA categories -> self canonical
# "cat" illa na "cat|type"
SELF = [
    "office-wear", "t-shirt", "jump-suit", "maxi-dresses", "leggings", "shawls",
    "college-wear", "night-suits", "palazzo", "kurta-sets", "crop-tops",
    "dresses|maxi-dresses", "dresses|floral-dresses", "dresses|casual-dresses",
]
# Products illa categories (saree, party-wear, western-wear...) list la serkkala,
# so automatic ah shop page ku canonical povum. Products add pannina SELF la serunga.

START = "<!-- AURA-CANON-START"
END = "<!-- AURA-CANON-END -->"

BLOCK = START + ''' (dynamic rel="canonical" for shop categories) -->
<script>
(function () {
  var ORIGIN = "__ORIGIN__", PATH = "__PATH__";
  var SELF = __SELF__;
  var p = new URLSearchParams(location.search);
  var cat = p.get("cat"), type = p.get("type");
  var key = cat ? (type ? cat + "|" + type : cat) : "";
  var href = ORIGIN + PATH;
  if (key && SELF.indexOf(key) > -1) {
    href += "?cat=" + encodeURIComponent(cat) + (type ? "&type=" + encodeURIComponent(type) : "");
  }
  var l = document.createElement("link");
  l.rel = "canonical"; l.href = href;
  document.head.appendChild(l);
})();
</script>
''' + END

BLOCK = (BLOCK.replace("__ORIGIN__", DOMAIN)
              .replace("__PATH__", SHOP_PATH)
              .replace("__SELF__", json.dumps(SELF)))

root = os.path.dirname(os.path.abspath(__file__))

# ---------- 1. shop.html ----------
path = os.path.join(root, "shop.html")
with open(path, "r", encoding="utf-8") as f:
    html = f.read()

# paiya dynamic block irundha remove
html = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\s*", "", html, flags=re.S)
# static canonical remove
html = re.sub(r'[ \t]*<link\s+rel=["\']canonical["\'][^>]*>\s*', "", html, flags=re.I)

i = html.lower().rfind("</head>")
if i == -1:
    raise SystemExit("shop.html la </head> illa")
html = html[:i] + BLOCK + "\n" + html[i:]

with open(path, "w", encoding="utf-8") as f:
    f.write(html)
print("shop.html updated")

# ---------- 2. sitemap.xml ----------
sm_path = os.path.join(root, "sitemap.xml")
if os.path.exists(sm_path):
    with open(sm_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    lines = [l for l in lines if "?cat=" not in l]           # paiya category entries remove
    new = []
    for k in SELF:
        cat, _, typ = k.partition("|")
        u = f"{DOMAIN}{SHOP_PATH}?cat={cat}" + (f"&amp;type={typ}" if typ else "")
        new.append(f"  <url><loc>{u}</loc></url>")
    j = max(n for n, l in enumerate(lines) if "</urlset>" in l)
    lines[j:j] = new
    with open(sm_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("sitemap.xml: added", len(new), "category URLs")