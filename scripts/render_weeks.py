"""Generate approved canonical weekly pages while preserving legacy entries."""
import html,json,re,posixpath
from urllib.parse import urlsplit
def esc(v): return html.escape(str(v or ''),quote=True)

# Approved report text uses the small Markdown subset needed by the journal:
# paragraphs, unordered lists, inline emphasis and public links.
INLINE = re.compile(r'\[([^\]\n]+)\]\((https?://[^\s)]+)\)|\*\*([^*\n]+)\*\*|\*([^*\n]+)\*')

def approved_inline(markdown):
    parts = []
    offset = 0
    for match in INLINE.finditer(markdown):
        parts.append(esc(markdown[offset:match.start()]))
        label, url, strong, italic = match.groups()
        if url:
            target = urlsplit(url)
            if not target.hostname or target.username or target.password:
                raise ValueError('Invalid approved publication link')
            parts.append(f'<a href="{esc(url)}">{esc(label)}</a>')
        elif strong:
            parts.append(f'<strong>{esc(strong)}</strong>')
        else:
            parts.append(f'<em>{esc(italic)}</em>')
        offset = match.end()
    parts.append(esc(markdown[offset:]))
    return ''.join(parts)

def approved_body(markdown):
    parts = []
    items = []
    for block in re.split(r'\n\s*\n', markdown.strip()):
        lines = block.splitlines()
        if all(line.startswith('- ') for line in lines):
            items.extend(f'<li>{approved_inline(line[2:])}</li>' for line in lines)
            continue
        if items:
            parts.append('<ul>'+''.join(items)+'</ul>')
            items.clear()
        parts.append(f'<p>{approved_inline(block)}</p>')
    if items:
        parts.append('<ul>'+''.join(items)+'</ul>')
    return ''.join(parts)

def render_weeks(dest):
    d=json.loads((dest/'data/journal.json').read_text())
    weeks=sorted(d['weeks'],key=lambda w:w['date'],reverse=True)
    generated=[w for w in weeks if w.get('render_mode')=='canonical']
    if not generated:return
    artifacts={a['id']:a for a in d['artifacts']}
    projects={p['id']:p for p in d['projects']}
    def preview_src(value,base,prefix):
        if not isinstance(value,str) or not value:return None
        u=urlsplit(value)
        if u.scheme=='https' and u.netloc and not u.username and not u.password:return value
        if u.scheme or u.netloc or value.startswith('/'):return None
        local=posixpath.normpath(posixpath.join(base,value))
        if local.startswith('../') or not (dest/local).is_file():return None
        return prefix+local
    def preview(src,href,title):
        return f'<a class="journal-thumb" href="{esc(href)}"><img loading="lazy" src="{esc(src)}" alt=""><span>{esc(title)}</span></a>'
    def approved_content(w,prefix):
        sections=[]
        shown=set()
        for section in w['publication_sections']:
            thumbs=[]
            for ident in section.get('artifact_ids',[]):
                item=artifacts[ident]
                if item['display'] in ('hidden','archived') or ident in shown:
                    continue
                src=preview_src(item.get('thumbnail'),'artifacts',prefix)
                if src and len(thumbs)<3:
                    thumbs.append(preview(src,f'{prefix}artifacts/index.html#{ident}',item['title']))
                    shown.add(ident)
            gallery='<div class="journal-thumbs" aria-label="Related artifact and project previews">'+''.join(thumbs)+'</div>' if thumbs else ''
            body=approved_body(section['markdown'])
            if len(section['markdown'])>600:
                body=f'<details class="journal-more"><summary>Read full section</summary><div class="journal-expanded">{body}</div></details>'
            sections.append(f'<section class="journal-section"><h2>{esc(section["heading"])}</h2>{body}{gallery}</section>')
        return ''.join(sections)
    def content(w,prefix):
        if 'publication_sections' in w:
            return approved_content(w,prefix)
        sections=[]
        shown=set()
        for a in d['activities']:
            if a['journal_date']!=w['date']:continue
            links=[]
            thumbs=[]
            for ident in a.get('artifact_ids',[]):
                item=artifacts[ident]
                if item['display'] not in ('hidden','archived'):
                    href=f'{prefix}artifacts/index.html#{ident}'
                    destination = item['destination'] if item.get('access_status') == 'Approved public-safe link' else href
                    links.append(f'<a href="{esc(destination)}">{esc(item["title"])}</a>')
                    src=preview_src(item.get('thumbnail'),'artifacts',prefix)
                    if src and ident not in shown and len(thumbs)<3:
                        thumbs.append(preview(src,href,item['title']))
                        shown.add(ident)
            if a.get('project_id'):
                p=projects[a['project_id']]
                links.insert(0,f'<a href="{prefix}projects/{esc(p["id"])}.html">{esc(p["name"])}</a>')
                if not thumbs and p['id'] not in shown and p.get('display') not in ('hidden','archived'):
                    src=preview_src(p.get('thumbnail'),'projects',prefix)
                    if src:
                        thumbs.append(preview(src,f'{prefix}projects/{p["id"]}.html',p['name']+' — project'))
                        shown.add(p['id'])
            gallery='<div class="journal-thumbs" aria-label="Related artifact and project previews">'+''.join(thumbs)+'</div>' if thumbs else ''
            outcome=f'<p><strong>Outcome:</strong> {esc(a["outcome"])}</p>' if a.get('outcome') else ''
            summary=a["summary"]
            body=f'<p>{esc(summary)}</p>{outcome}'
            if len(summary)>240 or outcome:
                lead=re.split(r'(?<=[.!?])\s+',summary,maxsplit=1)[0]
                if len(lead)>240: lead=summary[:237].rsplit(' ',1)[0]+'…'
                body=f'<p>{esc(lead)}</p><details class="journal-more"><summary>Read full section</summary><div class="journal-expanded">{body}</div></details>'
            sections.append(f'<section class="journal-section"><h2>{esc(a["section"])}</h2>{body}<p>{" · ".join(links)}</p>{gallery}</section>')
        return f'<p>{esc(w["overview"])}</p>'+''.join(sections)+f'<section class="journal-section"><h2>Next steps</h2><p>{esc(w["next_steps"])}</p></section>'
    for w in generated:
        title=esc(w['title'])
        page=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | Weekly Journal</title><link rel="stylesheet" href="../site.css"></head><body><header><div class="shell"><p class="eyebrow">CITL AI STRATEGIST</p><a class="brand" href="../index.html">Weekly Journal</a><nav aria-label="Main navigation"></nav></div></header><main class="shell"><h1>{title}</h1>{content(w,"../")}</main><footer></footer></body></html>'
        (dest/'journal'/f'{w["date"]}.html').write_text(page,encoding='utf-8')
    latest=weeks[0]
    if latest.get('render_mode')=='canonical':
        path=dest/'index.html';s=path.read_text()
        start=s.index('<section id="',s.index('<span id="journal"></span>'))
        finish=s.index('<section class="featured-projects">',start)
        label = "LATEST ENTRY" if latest.get("entry_kind") == "daily" else "LATEST WEEK"
        block=f'<section id="{latest["date"]}" class="latest"><p class="eyebrow">{label} · {latest["date"]}</p><h2><a href="journal/{latest["date"]}.html">{esc(latest["title"])}</a></h2>{content(latest,"")}</section>'
        s=s[:start]+block+s[finish:]
        earlier=''.join(f'<p id="{w["date"]}"><a href="journal/{w["date"]}.html">{esc(w["title"])}</a></p>' for w in weeks[1:])
        s,n=re.subn(r'(<h2>Earlier entries</h2>)[\s\S]*?(<p><a href="archive/index.html">Browse all years</a></p>)',lambda m:m[1]+earlier+m[2],s,count=1)
        if n!=1:raise ValueError('Missing homepage archive section')
        path.write_text(s,encoding='utf-8')
    for year in sorted({w['date'][:4] for w in generated}):
        path=dest/'archive'/f'{year}.html'
        links=''.join(f'<p><a href="../journal/{w["date"]}.html">{esc(w["title"])}</a></p>' for w in weeks if w['date'].startswith(year))
        if path.exists():
            s=path.read_text()
            s,n=re.subn(r'(<h2>(?:Weekly|Journal) entries</h2>)[\s\S]*?(?=<h2>|</main>)',lambda _: "<h2>Journal entries</h2>"+links,s,count=1)
            if n!=1:raise ValueError('Missing annual weekly section')
        else:
            s=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{year} archive | Weekly Journal</title><link rel="stylesheet" href="../site.css"></head><body><header><nav aria-label="Main navigation"></nav></header><main class="shell"><h1>{year} archive</h1><h2>Journal entries</h2>{links}</main><footer></footer></body></html>'
            index=dest/'archive/index.html';old=index.read_text();index.write_text(old.replace('</main>',f'<p><a href="{year}.html">{year}</a></p></main>',1),encoding='utf-8')
        path.write_text(s,encoding='utf-8')
    print(f'Rendered {len(generated)} approved canonical weekly pages.')
