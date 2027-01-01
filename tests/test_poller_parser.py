import hashlib, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.parse_minutes import parse
from tools.poller import poll
DATE = "2026-11-23"; ROOT = Path(__file__).resolve().parents[1]
URLS = {"agenda": "https://legacy.co.kerr.tx.us/commcrt/agenda/2026/2026-11-23%20Agenda.pdf",
        "minutes": "https://legacy.co.kerr.tx.us/commcrt/minutes/2026/2026-11-23_REGULAR_MEETING-(CCO).pdf"}
class TestParser(unittest.TestCase):
    def test_pilot(self):
        pilot = json.loads((ROOT / "data/kerr-county/pilot/decisions.json").read_text())
        got = parse(ROOT / "data/kerr-county/raw/minutes_2026-11-23.pdf", DATE, {})
        self.assertEqual(len(got), len(pilot))
        for g, p in zip(got, pilot):
            self.assertEqual(g["order_no"], p["order"]); self.assertEqual(g["_item"], p["item"])
            self.assertEqual(g["_vote_tally"], p["vote"]); self.assertEqual(g["amount"], float(p["first_amount"][1:].replace(",", "")) if p["first_amount"] else None)
        self.assertEqual(got[-1]["outcome"], "incomplete"); self.assertTrue(all(d["outcome"] == "approved" for d in got[:-1]))
class TestPoller(unittest.TestCase):
    def test_manifest_and_idempotent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            m1 = poll(DATE, td, URLS); m2 = poll(DATE, td, URLS)
            self.assertEqual(m1, m2)
            for name, e in m1.items():
                self.assertEqual(hashlib.sha256((Path(td) / "raw" / name).read_bytes()).hexdigest(), e["sha256"])
                self.assertEqual(len(e["sha256"]), 64)
            self.assertEqual(m1["minutes_2026-11-23.pdf"]["sha256"], "28cdd3285802cca999671343c990b5c3eb24c239fbb6562bbfc11ac15501b579")
if __name__ == "__main__": unittest.main()
