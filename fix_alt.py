import os, re

SKIP_DIRS = {"node_modules", ".git", "admin", "js", "css", "assets", "images", "video", "realtime-images"}

# filename la indha word irundha, indha alt podum (venum na maathunga)
MAP = {
    "logo": "AURA logo",
    "story1": "Rust red silk saree look from AURA First Light story",
    "story2": "AURA Wedding Circle celebration collection",
    "story3": "AURA Golden Hour evening wear",
    "trend-1": "Latest trending kurta set from AURA",
    "trend-2": "Trending women's dress from AURA",
    "trend-3": "New season style from AURA",
    "partywear": "Party wear dress from AURA",
}

def make_alt(src):
    base = os.path.splitext(os.path.basename(src))[0]
    low = base.lower()
    for key, val in MAP.items():
        if key in low:
            return val
    words = re.sub(r"[-_()]+", " ", base)
    words = re.sub(r"\s+", " ", words).strip()
    return (words.title() + " - AURA") if words else "AURA fashion"

ALT_RE = re.compile(r'(?<=\s)alt(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+))?(?=[\s/>])', re.I)
SRC_RE = re.compile(r'\ssrc\s*=\s*["\']([^"\']+)["\']', re.I)

def fix_tag(m):
    tag = m.group(0)
    if "${" in tag:                      # JS template images skip
        return tag
    s = SRC_RE.search(tag)
    if not s:
        return tag
    am = ALT_RE.search(tag)
    if am:
        val = re.search(r'=\s*["\']?([^"\']*)', am.group(0))
        if val and val.group(1).strip():  # already nalla alt irukku
            return tag
        new_alt = make_alt(s.group(1))
        return tag[:am.start()] + f'alt="{new_alt}"' + tag[am.end():]
    new_alt = make_alt(s.group(1))
    return re.sub(r"<img\b", f'<img alt="{new_alt}"', tag, count=1, flags=re.I)

root = os.path.dirname(os.path.abspath(__file__))
total = 0
for folder, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for name in files:
        if not name.lower().endswith(".html"):
            continue
        path = os.path.join(folder, name)
        with open(path, "r", encoding="utf-8") as f:
            html = f.read()
        new = re.sub(r"<img\b[^>]*>", fix_tag, html, flags=re.I | re.S)
        if new != html:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            total += 1
            print("fixed:", os.path.relpath(path, root))
print("Files updated:", total)