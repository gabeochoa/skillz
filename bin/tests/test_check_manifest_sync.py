import json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from check_manifest_sync import main
class T(unittest.TestCase):
    def test_drift_fails(self):
        with tempfile.TemporaryDirectory() as d:
            r=pathlib.Path(d); (r/"g/s").mkdir(parents=True); (r/"g/s/SKILL.md").write_text("x")
            (r/"manifest.json").write_text(json.dumps({"counts":{"tracked_skills":99,"by_group":{"g":1}},"skills":[{"slug":"s","group":"g","source_path":"g/s"}]}))
            (r/"MANIFEST.md").write_text("| **total** | **99** |\n s")
            (r/"README.md").write_text("contains 99 skills")
            self.assertEqual(main(r),1)  # the past mistake: hand count 99 vs 1 real skill
    def test_sync_passes(self):
        with tempfile.TemporaryDirectory() as d:
            r=pathlib.Path(d); (r/"g/s").mkdir(parents=True); (r/"g/s/SKILL.md").write_text("x")
            (r/"manifest.json").write_text(json.dumps({"counts":{"tracked_skills":1,"by_group":{"g":1}},"skills":[{"slug":"s","group":"g","source_path":"g/s"}]}))
            (r/"MANIFEST.md").write_text("| **total** | **1** |\n s")
            (r/"README.md").write_text("contains 1 skills")
            self.assertEqual(main(r),0)
if __name__=="__main__": unittest.main()
