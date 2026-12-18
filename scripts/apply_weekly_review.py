"""Apply an explicitly approved weekly review to a candidate registry; never publish."""
import argparse, copy, datetime as dt, hashlib, json, pathlib, re
from urllib.parse import urlsplit

ROOT=pathlib.Path(__file__).resolve().parents[1]
def require(ok,message):
    if not ok: raise ValueError(message)
def date(value):
    require(isinstance(value,str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',value)),'Invalid ISO date')
    return dt.date.fromisoformat(value)
def plain(v,label):
    require(isinstance(v,str) and bool(v.strip()),'Missing '+label)
    return v.strip()
def link(v):
    v=plain(v,'destination')
    u=urlsplit(v)
    require(u.scheme in ('http','https') and u.hostname and not u.username and not u.password,'Unsafe destination')
    return v
def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def apply(registry,package,approved=False):
    require(approved,'Explicit public-safe approval required')
    require(package.get('schema')=='citl-weekly-approved-v1','Unsupported review schema')
    require(package.get('base_digest')==digest(registry),'Registry changed; reconcile review against current base')
    require(set(package)<= {'schema','base_digest','week','activities','artifacts','project_updates'},'Unsupported package fields')
    out=copy.deepcopy(registry)
    week=package['week']
    require(set(week)<= {'date','title','overview','next_steps','publication_sections'},'Unsupported week fields')
    end=date(week['date'])
    prior=max(date(w['date']) for w in out['weeks'] if w.get('entry_kind') != 'daily')
    require(end==prior+dt.timedelta(days=7) and end.weekday()==4,'Week must follow latest recorded Friday')
    for key in ('title','overview','next_steps'): plain(week.get(key),key)
    projects={p['id']:p for p in out['projects']}
    artifacts={a['id']:a for a in out['artifacts']}
    destinations={a.get('destination','').split('?')[0].rstrip('/') for a in artifacts.values()}
    seen=set()
    for item in package.get('artifacts',[]):
        require(set(item)<= {'id','title','description','type','date','projects','collection','destination','source_platform','registered_at','registered_date','attribution_status','attribution_evidence','contribution','access_status','date_basis','tags'},'Unsupported artifact fields')
        a=copy.deepcopy(item)
        ident=plain(a.get('id'),'artifact ID')
        require(re.fullmatch(r'artifact-[A-Za-z0-9-]+',ident) and ident not in artifacts,'Invalid or duplicate artifact ID')
        for key in ('title','description','type','collection','source_platform','attribution_evidence','contribution'): plain(a.get(key),key)
        require(a.get('attribution_status')=='verified','New artifact attribution must be verified')
        require(a.get('access_status')=='Approved public-safe link','Public-safe link approval required')
        dest=link(a.get('destination')).split('?')[0].rstrip('/')
        require(dest not in destinations,'Duplicate destination')
        require(isinstance(a.get('projects'),list) and set(a['projects'])<=projects.keys(),'Unknown artifact project')
        if a.get('date'): date(a['date'])
        else: a['date']=None
        stamp=dt.datetime.fromisoformat(plain(a.get('registered_at'),'registration timestamp').replace('Z','+00:00'))
        require(stamp.utcoffset()==dt.timedelta(0),'Registration timestamp must be UTC')
        require(date(a['registered_date'])==stamp.date(),'Registration date must match UTC timestamp')
        a.update(year=a['date'][:4] if a['date'] else None,url='../artifacts/index.html#'+ident,display='standard',pin_order=0,thumbnail=None,thumbnail_status='Preview pending',search_text=' · '.join([a['title'],a['description'],a['collection'],a['type']]))
        artifacts[ident]=a; destinations.add(dest);out['artifacts'].append(a)
    for item in package.get('activities',[]):
        require(set(item)<= {'id','date','section','project_id','summary','outcome','artifact_ids'},'Unsupported activity fields')
        a=copy.deepcopy(item)
        ident=plain(a.get('id'),'activity ID')
        require(re.fullmatch(r'[A-Za-z0-9-]+',ident) and ident not in seen and all(x['id']!=ident for x in out['activities']),'Duplicate or invalid activity ID')
        seen.add(ident)
        require(prior<=date(a['date'])<=end,'Activity outside review date range')
        plain(a.get('section'),'activity section');plain(a.get('summary'),'activity summary')
        require(a.get('project_id') in projects or a.get('project_id') is None,'Unknown activity project')
        require(isinstance(a.get('artifact_ids',[]),list) and set(a.get('artifact_ids',[]))<=artifacts.keys(),'Unknown activity artifact')
        a.update(journal_date=week['date'],classification_status='confirmed' if a.get('project_id') else 'unclassified')
        out['activities'].append(a)
    sections=week.get('publication_sections',[])
    if 'publication_sections' in week:
        require(isinstance(sections,list) and bool(sections),'Missing approved publication sections')
        for section in sections:
            require(set(section)<= {'heading','markdown','artifact_ids'},'Unsupported publication section fields')
            plain(section.get('heading'),'publication section heading')
            plain(section.get('markdown'),'approved publication Markdown')
            require(isinstance(section.get('artifact_ids',[]),list) and set(section.get('artifact_ids',[]))<=artifacts.keys(),'Unknown publication preview artifact')
    require(bool(seen) or bool(sections),'Weekly review must contain approved activities or a synthesis')
    updated=set()
    for edit in package.get('project_updates',[]):
        require(set(edit)=={'id','base','changes'},'Invalid project update')
        pid=edit['id'];require(pid in projects and pid not in updated,'Invalid or duplicate project update');updated.add(pid)
        p=projects[pid];changes=edit['changes'];base=edit['base']
        require(bool(changes) and set(changes)==set(base) and set(changes)<={'progress','next_steps','status'},'Unsupported project update fields')
        for k,v in changes.items():
            require(p.get(k)==base[k],'Stale project field')
            p[k]=plain(v,k)
        p['snapshot_updated']=week['date']
    out['weeks'].insert(0,dict(week,render_mode='canonical'))
    return out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('package',nargs='?');p.add_argument('--base-digest',action='store_true');p.add_argument('--approved-public-safe',action='store_true');p.add_argument('--output',type=pathlib.Path)
    args=p.parse_args();base=json.loads((ROOT/'data/journal.json').read_text())
    if args.base_digest: print(digest(base));return
    require(args.package,'Review package required')
    candidate=apply(base,json.loads(pathlib.Path(args.package).read_text()),args.approved_public_safe)
    print('Candidate counts:',{k:len(candidate[k]) for k in ('weeks','activities','artifacts','projects')})
    if args.output:
        target=args.output.resolve();require(ROOT not in target.parents and not target.exists(),'Output must be a new path outside checkout')
        target.write_text(json.dumps(candidate,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__': main()
