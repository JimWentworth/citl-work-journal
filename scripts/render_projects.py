"""Build project dashboards at stable URLs; original source pages are retained in Git."""
import json, re, html
def render_projects(dest):
    data=json.loads((dest/'data/journal.json').read_text())
    template=(dest/'projects/detail.html').read_text()
    for p in data['projects']:
        ident=p['id']
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',ident) or ident in ('index','detail'):
            raise ValueError("Invalid project route: "+ident)
        title=html.escape(p['name'],quote=True)
        page=template.replace('<title>Project | Weekly Journal</title>',f'<title>{title} | Weekly Journal</title>').replace('<h1 id="project-title">Project</h1>',f'<h1 id="project-title" data-project-id="{ident}">{title}</h1>')
        original=dest/'projects'/f'{ident}.html'
        # Retain customized legacy content as a separately linked historical reference.
        if original.exists():
            legacy=dest/'projects'/f'{ident}-history.html'
            legacy.write_text(original.read_text())
        if p.get('record_kind') == 'collection':
            page = page.replace('<section id="project-content">Loading project…</section>', '<p>This collection has moved to the artifact library.</p><p><a href="../artifacts/presentations.html">Open the Presentations collection</a></p>').replace('<script src="../project-detail.js"></script>', '')
        original.write_text(page)
    print(f"Generated {len(data['projects'])} project dashboards.")
