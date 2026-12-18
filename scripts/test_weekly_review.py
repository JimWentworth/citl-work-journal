"""Synthetic round trip, no production data mutation."""
import copy, datetime as dt, json, pathlib, tempfile, unittest
from apply_weekly_review import apply,digest
from render_weeks import render_weeks, approved_body
ROOT=pathlib.Path(__file__).resolve().parents[1]
class WeeklyReview(unittest.TestCase):
    def setUp(self):
        self.base=json.loads((ROOT/'data/journal.json').read_text())
        prior=max(dt.date.fromisoformat(w['date']) for w in self.base['weeks'] if w.get('entry_kind') != 'daily')
        end=(prior+dt.timedelta(days=7)).isoformat()
        self.pid=self.base['projects'][0]['id']
        self.pkg={'schema':'citl-weekly-approved-v1','base_digest':digest(self.base),'week':{'date':end,'title':'Synthetic test week','overview':'Synthetic & <test>','next_steps':'Synthetic next steps'},'activities':[{'id':'test-week-activity','date':end,'section':'Test activity','project_id':self.pid,'summary':'Synthetic activity','artifact_ids':['artifact-test-week']}],'artifacts':[{'id':'artifact-test-week','title':'Synthetic resource','description':'Synthetic description','type':'Google Docs','date':None,'projects':[self.pid],'collection':'Test','destination':'https://example.invalid/test-week','source_platform':'Test','registered_at':end+'T14:00:00Z','registered_date':end,'attribution_status':'verified','attribution_evidence':'Synthetic confirmation','contribution':'Synthetic author','access_status':'Approved public-safe link'}],'project_updates':[]}
    def test_round_trip(self):
        candidate=apply(self.base,self.pkg,True)
        self.assertEqual(len(candidate['weeks']),len(self.base['weeks'])+1)
        self.assertEqual(len(candidate['activities']),len(self.base['activities'])+1)
        self.assertEqual(len(candidate['artifacts']),len(self.base['artifacts'])+1)
        self.assertEqual(digest(self.base),self.pkg['base_digest'])
        with tempfile.TemporaryDirectory() as tmp:
            dest=pathlib.Path(tmp)
            for folder in ('journal','archive','data'): (dest/folder).mkdir()
            for path in ('index.html','archive/index.html'):
                (dest/path).write_text((ROOT/path).read_text())
            year=self.pkg['week']['date'][:4]
            source=ROOT/'archive'/f'{year}.html'
            if source.exists(): (dest/'archive'/source.name).write_text(source.read_text())
            (dest/'data/journal.json').write_text(json.dumps(candidate))
            (dest/'thumbnails').mkdir()
            (dest/'thumbnails/test.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            candidate['artifacts'][-1]['thumbnail']='../thumbnails/test.svg'
            (dest/'data/journal.json').write_text(json.dumps(candidate))
            render_weeks(dest)
            page=(dest/'journal'/f'{self.pkg["week"]["date"]}.html').read_text()
            self.assertIn('Synthetic &amp; &lt;test&gt;',page)
            self.assertIn('artifact-test-week',page)
            self.assertIn('class="journal-thumb" href="../artifacts/index.html#artifact-test-week"',page)
            self.assertIn('src="../thumbnails/test.svg"',page)
            self.assertIn('src="thumbnails/test.svg"',(dest/'index.html').read_text())
            self.assertIn('Synthetic test week',(dest/'index.html').read_text())
            self.assertIn('Synthetic test week',(dest/'archive'/f'{year}.html').read_text())
    def test_approval(self):
        with self.assertRaises(ValueError):apply(self.base,self.pkg)
    def test_synthesis_preserves_markup_without_duplicate_activity(self):
        self.pkg['activities']=[]
        self.pkg['week']['publication_sections']=[{
            'heading':'Key projects',
            'markdown':'- **Project.** Review *the work*. [Deliverable](https://example.invalid/test-week)\n\n- Second item.',
            'artifact_ids':['artifact-test-week'],
        }]
        candidate=apply(self.base,self.pkg,True)
        self.assertEqual(candidate['activities'],self.base['activities'])
        section=candidate['weeks'][0]['publication_sections'][0]
        self.assertEqual(section,self.pkg['week']['publication_sections'][0])
        self.assertEqual(approved_body(section['markdown']),
            '<ul><li><strong>Project.</strong> Review <em>the work</em>. <a href="https://example.invalid/test-week">Deliverable</a></li><li>Second item.</li></ul>')
        self.assertEqual(approved_body('Literal <script>'),'<p>Literal &lt;script&gt;</p>')
    def test_stale(self):
        self.pkg['base_digest']='stale'
        with self.assertRaises(ValueError):apply(self.base,self.pkg,True)
    def test_duplicate(self):
        self.pkg['artifacts'][0]['destination']=self.base['artifacts'][0]['destination']
        with self.assertRaises(ValueError):apply(self.base,self.pkg,True)
    def test_unverified(self):
        self.pkg['artifacts'][0]['attribution_status']='unverified'
        with self.assertRaises(ValueError):apply(self.base,self.pkg,True)
    def test_bad_id(self):
        self.pkg['artifacts'][0]['id']='artifact-test_bad'
        with self.assertRaises(ValueError):apply(self.base,self.pkg,True)
    def test_bad_reference(self):
        self.pkg['activities'][0]['artifact_ids']=['missing']
        with self.assertRaises(ValueError):apply(self.base,self.pkg,True)
    def test_replay(self):
        candidate=apply(self.base,self.pkg,True)
        self.pkg['base_digest']=digest(candidate)
        with self.assertRaises(ValueError):apply(candidate,self.pkg,True)
if __name__=='__main__':unittest.main()
