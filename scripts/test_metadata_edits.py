import copy, json, unittest
from pathlib import Path
from apply_metadata_edits import apply, SCHEMA

ROOT=Path(__file__).resolve().parents[1]
class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.d=json.loads((ROOT/"data/journal.json").read_text())
        self.a=next(a for a in self.d["artifacts"] if a.get("projects")==[] and a.get("title"))
        self.id=self.a["id"]
    def package(self, changes):
        return {"schema":"citl-publication-review-v1","batches":[{"schema":SCHEMA,"edits":[{"id":self.id,"base":{k:self.a.get(k) for k in changes},"changes":changes}]}]}
    def test_round_trip(self):
        before=copy.deepcopy(self.d)
        pid=self.d["projects"][0]["id"]
        result,n=apply(self.d,self.package({"description":"Synthetic test only","projects":[pid],"date":"2024-01-15"}),ROOT)
        a=next(a for a in result["artifacts"] if a["id"]==self.id)
        self.assertEqual(n,1)
        self.assertEqual(a["year"],"2024")
        self.assertEqual(a["projects"],[pid])
        self.assertIn("Synthetic test only",a["search_text"])
        self.assertEqual(a["destination"],self.a["destination"])
        self.assertEqual(a["url"],self.a["url"])
        self.assertEqual(len(result["artifacts"]),len(before["artifacts"]))
        self.assertEqual(self.d,before)
        self.assertEqual([x for x in result["artifacts"] if x["id"]!=self.id],[x for x in before["artifacts"] if x["id"]!=self.id])
        self.assertEqual(result["projects"],before["projects"])
    def test_conflict(self):
        p=self.package({"title":"Test"})
        p["batches"][0]["edits"][0]["base"]["title"]="Outdated title"
        with self.assertRaisesRegex(ValueError,"stale base"): apply(self.d,p,ROOT)
    def test_unknown_project(self):
        with self.assertRaisesRegex(ValueError,"unknown project"): apply(self.d,self.package({"projects":["not-real"]}),ROOT)
    def test_bad_url(self):
        with self.assertRaisesRegex(ValueError,"invalid destination"): apply(self.d,self.package({"destination":"javascript:alert(1)"}),ROOT)
    def test_unapproved_link(self):
        with self.assertRaisesRegex(ValueError,"public-safe"): apply(self.d,self.package({"destination":"https://example.org/new"}),ROOT)
    def test_invalid_date(self):
        with self.assertRaises(ValueError): apply(self.d,self.package({"date":"2026-02-30"}),ROOT)
    def test_unsupported_fields(self):
        with self.assertRaisesRegex(ValueError,"invalid patch"): apply(self.d,self.package({"id":"changed"}),ROOT)
    def test_mixed_batches(self):
        p=self.package({"title":"Test"});p["batches"].append({"schema":"citl-work-capture-v1","drafts":[]})
        with self.assertRaisesRegex(ValueError,"only metadata"): apply(self.d,p,ROOT)
if __name__=="__main__": unittest.main()
