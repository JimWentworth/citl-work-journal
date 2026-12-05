import json, re, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((root/'data/journal.json').read_text())
errors=[]
def check(ok,msg):
    if not ok: errors.append(msg)
check(d.get('schema_version')==1,'Invalid schema version')
for key in ('artifacts','projects','activities','weeks','metrics'):
    check(isinstance(d.get(key),list),f'Missing array: {key}')
projects={p['id'] for p in d['projects']}
check(len(projects)==len(d['projects']),'Duplicate project IDs')
ids=[a['id'] for a in d['artifacts']]
check(len(ids)==len(set(ids)),'Duplicate artifact IDs')
cards=set(re.findall(r'<article\b[^>]*\bid="(artifact-[^"]+)"',(root/'artifacts/index.html').read_text()))
check(all(re.fullmatch(r'artifact-[a-zA-Z0-9-]+', i) for i in ids),'Invalid artifact identifier')
weeks={w['date'] for w in d['weeks']}
for a in d['artifacts']:
    check(set(a['projects'])<=projects,'Unknown artifact project: '+a['id'])
    check(a['url'].endswith('#'+a['id']),'Invalid anchor: '+a['id'])
    check(bool(a.get('destination')),'Missing destination: '+a['id'])
    check(a.get('display') in ('standard','featured','archived','hidden'),'Invalid display: '+a['id'])
    if a.get('thumbnail') and not a['thumbnail'].startswith(('https://','http://')): check((root/'artifacts'/a['thumbnail']).is_file(),'Missing thumbnail: '+a['id'])
for a in d['activities']:
    check(not a.get('project_id') or a['project_id'] in projects,'Unknown activity project: '+a['id'])
    check(a['journal_date'] in weeks,'Missing week: '+a['id'])
if errors:
    print('\n'.join(errors)); sys.exit(1)
print(f"Validated {len(ids)} artifacts, {len(projects)} projects, {len(d['activities'])} activities, {len(weeks)} weeks.")
