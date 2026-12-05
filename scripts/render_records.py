"""Synchronize published views with canonical records, preserving existing cards and custom project pages."""
import json, re, html, pathlib
def esc(x):
    return html.escape(str(x or ""), quote=True)
def script_json(x):
    return json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")
def replace_json(s, ident, value):
    pattern = r'(<script[^>]*id="' + ident + r'"[^>]*>)[\s\S]*?(</script>)'
    s,n = re.subn(pattern, lambda m:m[1]+script_json(value)+m[2],s)
    if n != 1: raise ValueError("Missing JSON block "+ident)
    return s
def render(dest):
    d=json.loads((dest/'data/journal.json').read_text())
    path=dest/'artifacts/index.html'
    s=path.read_text()
    old=json.loads(re.search(r'<script[^>]*id="global-data"[^>]*>([\s\S]*?)</script>',s)[1])
    records={a['id']:a for a in d['artifacts']}
    def card(a):
        thumb=a.get('thumbnail')
        img=f'<img class="artifact-preview" loading="lazy" src="{esc(thumb)}" alt="{esc(a["title"])} preview">' if thumb else ''
        desc=f'<p>{esc(a["description"])}</p>' if a.get('description') else ''
        text=' '.join(str(x or '') for x in [a['title'],a.get('description'),a.get('collection'),a.get('source_platform'),a.get('search_text'),' '.join(a.get('tags',[]))])
        return f'<article id="{esc(a["id"])}" data-display="{esc(a["display"])}" data-kind="{esc(a["type"])}" data-pin-order="{int(a.get("pin_order") or 0)}" class="item" data-category="{esc(a.get("collection"))}" data-search="{esc(text)}"><h2>{esc(a["title"])}</h2>{img}<p class="meta">{esc(a.get("collection"))} · {esc(a["type"])} · {esc(a.get("source_platform"))}</p>{desc}<a href="{esc(a["destination"])}">Open artifact</a><p class="meta">{esc(a.get("date"))}</p></article>'
    # Registration time is independent of original creation time. For legacy
    # imports on the same date, preserve reverse registry insertion order.
    ranked=sorted(enumerate(d['artifacts']),key=lambda pair:(pair[1].get('registered_at') or pair[1].get('registered_date') or pair[1].get('discovered_date') or '',pair[0]),reverse=True)
    recent=[a for _,a in ranked if (a.get('registered_at') or a.get('registered_date') or a.get('discovered_date')) and a['display']=='standard'][:24]
    recent_ids={a['id'] for a in recent}
    seen=set()
    def existing(m):
        ident=m[1]
        if ident not in records: return ''
        seen.add(ident)
        return '' if ident in recent_ids else card(records[ident])
    s=re.sub(r'<article\b[^>]*\bid="(artifact-[^"]+)"[^>]*>[\s\S]*?</article>',existing,s)
    extra=[a for a in d['artifacts'] if a['id'] not in seen and a['id'] not in recent_ids]
    marker='<div id="journal-default">'
    if marker not in s: raise ValueError("Artifact root missing")
    groups=''
    if recent:
        groups+='<details class="artifact-group" id="recently-registered" open><summary>Recently registered artifacts ('+str(len(recent))+')</summary><p class="meta">Newest registrations first; original creation dates may be earlier.</p><div class="cards">'+''.join(map(card,recent))+'</div></details>'
    if extra:
        groups+='<details class="artifact-group"><summary>Additional registered artifacts ('+str(len(extra))+')</summary><div class="cards">'+''.join(map(card,extra))+'</div></details>'
    s=s.replace(marker,marker+groups,1)
    recs=[r for r in old if r.get('type')!='Artifact']+[dict(type='Artifact',title=a['title'],year=a.get('year'),projects=a['projects'],collection=a.get('collection'),source_platform=a.get('source_platform'),text=' '.join(str(x or '') for x in [a.get('description'),a.get('source_platform'),a.get('search_text'),' '.join(a.get('tags',[]))]),url='index.html#'+a['id']) for a in d['artifacts']]
    s=replace_json(s,'global-data',recs)
    for ident,values,default in [('global-project',[(p['id'],p['name']) for p in d['projects']],'All projects'),('global-platform',[(s,s) for s in sorted({a.get('source_platform','Other / unknown') for a in d['artifacts']})],'All platforms'),('global-year',[(y,y) for y in sorted({str(a['year']) for a in d['artifacts'] if a.get('year')},reverse=True)],'All years')]:
        opts='<option value="">'+default+'</option>'+''.join(f'<option value="{esc(k)}">{esc(t)}</option>' for k,t in values)
        s=re.sub(r'(<select id="'+ident+r'">)[\s\S]*?(</select>)',lambda m:m[1]+opts+m[2],s)
    ids=re.findall(r'<article\b[^>]*\bid="(artifact-[^"]+)"',s)
    if len(ids)!=len(records) or set(ids)!=set(records): raise ValueError("Rendered artifact parity failed")
    path.write_text(s)
    path=dest/'reports/index.html'
    path.write_text(replace_json(path.read_text(),'report-data',d))
    path=dest/'projects/index.html'
    path.write_text(replace_json(path.read_text(),'project-data',d['projects']))
    print(f"Regenerated {len(ids)} artifact cards and report/project data snapshots.")
