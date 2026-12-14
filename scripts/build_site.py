"""Render shared navigation/footer into staged static Pages output."""
import pathlib, re, shutil, sys, tempfile, os, subprocess
root = pathlib.Path(__file__).resolve().parents[1]
dest = pathlib.Path(sys.argv[1]).resolve()
if dest == root or root in dest.parents:
    raise SystemExit("Stage outside repository")
nav = (root / "templates/navigation.html").read_text().strip()
footer = (root / "templates/footer.html").read_text().strip()
shutil.copytree(root, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", ".github", "__pycache__"))
if os.environ.get('CAPTURE_PUBLIC_PREVIEWS') == '1':
    subprocess.run(['node', str(root/'scripts/capture_website_previews.mjs'), str(dest)], check=True)
from render_records import render
render(dest)
from render_gallery import render_gallery
render_gallery(dest)
from render_projects import render_projects
render_projects(dest)
from render_weeks import render_weeks
render_weeks(dest)
pages = [dest / "index.html"]
for folder in ("archive", "artifacts", "capture", "journal", "projects", "reports"):
    pages.extend(sorted((dest / folder).glob("*.html")))
for page in pages:
    prefix = "../" * len(page.relative_to(dest).parent.parts)
    source = page.read_text(encoding="utf-8")
    n = nav.replace("{{prefix}}", prefix)
    f = footer.replace("{{prefix}}", prefix)
    source, count = re.subn(r'<nav\b[^>]*aria-label="Main navigation"[^>]*>[\s\S]*?</nav>', lambda _: n, source)
    if count != 1:
        raise SystemExit(f"{page}: expected one main navigation, found {count}")
    source, count = re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>', lambda _: f, source)
    if count != 1:
        raise SystemExit(f"{page}: expected one footer, found {count}")
    for link in re.findall(r'href="([^"]+)"', n + f):
        target = (page.parent / link.split("?")[0]).resolve()
        if not target.is_file():
            raise SystemExit(f"{page}: missing shared link {link}")
    page.write_text(source, encoding="utf-8")
print(f"Rendered and checked shared navigation/footer on {len(pages)} pages.")
