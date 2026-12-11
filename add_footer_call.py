import os

SCRIPT_TAG = '<script src="{path}js/footer-call.js"></script>'
MARKER = "footer-call.js"          # already add aagirukka nu check panna
SKIP_DIRS = {"node_modules", ".git", "admin"}   # venaam na folder names

root = os.path.dirname(os.path.abspath(__file__))
added, skipped, no_body = [], [], []

for folder, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for name in files:
        if not name.lower().endswith(".html"):
            continue
        full = os.path.join(folder, name)

        with open(full, "r", encoding="utf-8") as f:
            html = f.read()

        # footer illaadha page skip
        if "<footer" not in html.lower():
            skipped.append(os.path.relpath(full, root))
            continue

        # already irukku na skip
        if MARKER in html:
            skipped.append(os.path.relpath(full, root))
            continue

        idx = html.lower().rfind("</body>")
        if idx == -1:
            no_body.append(os.path.relpath(full, root))
            continue

        # subfolder la irundha ../ podanum
        depth = os.path.relpath(folder, root).count(os.sep) + (0 if folder == root else 1)
        prefix = "../" * depth
        tag = SCRIPT_TAG.format(path=prefix)

        html = html[:idx] + "  " + tag + "\n" + html[idx:]

        with open(full, "w", encoding="utf-8") as f:
            f.write(html)
        added.append(os.path.relpath(full, root))

print("Added   :", len(added))
for a in added: print("   +", a)
print("Skipped :", len(skipped))
for s in skipped: print("   -", s)
if no_body:
    print("No </body> found:")
    for n in no_body: print("   !", n)