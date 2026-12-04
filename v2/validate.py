"""Offline checks of generated preview navigation and data coverage."""
import json, sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

root=Path(sys.argv[1]).resolve()
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set(); self.cards=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a: self.ids.add(a["id"])
        if tag=="article" and "item" in a.get("class","").split(): self.cards+=1
        for k in ("href","src"):
            if k in a: self.links.append(a[k])

pages={}
for path in root.rglob("*.html"):
    p=Page(); p.feed(path.read_text(encoding="utf-8")); pages[path]=p
errors=[]
for path,p in pages.items():
    for url in p.links:
        u=urlsplit(url)
        if u.scheme or u.netloc: continue
        target=(path.parent/unquote(u.path)).resolve() if u.path else path
        if target.is_dir(): target=target/"index.html"
        if not target.is_relative_to(root) or not target.is_file():
            errors.append(f"{path.relative_to(root)}: broken local link {url}")
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append(f"{path.relative_to(root)}: missing anchor {url}")
for p in ["index.html","projects/index.html","artifacts/index.html","reports/index.html","archive/index.html"]:
    if not (root/p).is_file(): errors.append("Missing "+p)
data=Path(__file__).resolve().parent/"data"
artifacts=json.loads((data/"artifacts.json").read_text())["artifacts"]
projects=json.loads((data/"projects.json").read_text())["projects"]
visible_projects={p["id"] for p in projects if p.get("display")!="hidden"}
expected=sum(a.get("display")!="hidden" and (a.get("project_id") is None or a["project_id"] in visible_projects) and ((a.get("visibility")=="public" and a.get("review_status")=="approved") or (root.name=="v2-review" and a.get("visibility")=="public-source-unreviewed")) for a in artifacts)
if pages.get(root/"artifacts/index.html") and pages[root/"artifacts/index.html"].cards!=expected: errors.append("Artifact count mismatch")
if errors: raise SystemExit("\n".join(errors))
print(f"PASS: {len(pages)} HTML pages; {expected} artifact cards; local navigation and anchors checked. External links not verified.")
