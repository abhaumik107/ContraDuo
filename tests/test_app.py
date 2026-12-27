"""Run from the project folder:  python -m unittest discover -s tests
Uses a temporary data folder and fake model replies. No API calls, no model download."""
import json, os, re, sys, tempfile, unittest, zlib
from pathlib import Path

os.environ["CONTRACTIQ_DATA"] = TMP = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import retriever as store

def fake_embed(texts):
    out = np.zeros((len(texts), 256), np.float32)
    for row, text in zip(out, texts):
        for word in re.findall(r"[a-z]{4,}", text.lower()):
            row[zlib.crc32(word.encode()) % 256] += 1
        row /= np.linalg.norm(row) or 1
    return out
store.embed = fake_embed

import llm_config
from langgraph.types import Command
from agents import compliance
from agents.graph import build_graph
from analysis.constellation import local_links
from analysis.money_map import money_map
from rag import qa

SEEN = []      # every prompt sent to the fake model
MODE = {}      # switches that make the fake model misbehave

def fake_send(prompt):
    SEEN.append(prompt)
    body = prompt.split("\nReturn ONLY JSON")[0].rstrip()
    schema = json.loads(prompt.split("matching this schema:\n")[1].split("\n")[0])["title"] if "matching this schema" in prompt else None
    data = json.loads(body.rsplit("\n", 1)[1]) if body.rsplit("\n", 1)[-1].startswith("[{") else []
    if schema == "Clauses":
        found = re.findall(r"<section id=(\d+)>", body)
        return json.dumps({"clauses": [{"section": int(i), "title": f"T{i}", "category": "liability", "importance": 5,
                                        "obligations": [], "ambiguities": []} for i in found]})
    if schema == "Assessments":
        if MODE.get("skip"):
            return json.dumps({"items": []})
        return json.dumps({"items": [{"id": d["id"], "score": 8, "explanation": "WRITER-WHY", "problems": [],
                                      "counter_clause": f"Draft {len(SEEN)} for {d['id']}", "uncertainty": "Low",
                                      "source_ids": [d["evidence"][0]["source_id"], "INVENTED"] if d["evidence"] else ["INVENTED"]}
                                     for d in data]})
    if schema == "Critiques":
        ok = not MODE.pop("reject_once", False)
        return json.dumps({"items": [{"id": d["id"], "approved": ok, "feedback": "TOO-WEAK" if not ok else "fine"} for d in data]})
    if schema == "Findings":
        first = data[0]
        rule = first["configured_rules"][0]["source_id"]
        item = {"section": first["id"], "rule_id": rule, "category": "x", "status": "Potential Concern", "severity": "High",
                "excerpt": first["text"][:40], "explanation": "Conflicts.", "suggested_correction": "Cap it."}
        return json.dumps({"items": [item, item | {"rule_id": "FAKE"}, item | {"excerpt": "not in contract"},
                                     item | {"explanation": "Breaches Information Act, 1999."}]})
    if schema == "Presences":
        names = json.loads(body.split("contract: ", 1)[1].split("]. ")[0] + "]")
        return json.dumps({"items": [{"name": n, "present": "no", "section": 0, "excerpt": "", "explanation": "",
                                      "suggested_wording": ""} for n in names]})
    return "It is capped [S0]. See also [S99]."
llm_config._send = fake_send

TEXT = ["1. Liability\nThe Vendor liability for indirect loss or damages is unlimited. The fee is Rs. 6,00,000.",
        "2. Payment\nThe Client shall pay invoices within 120 days. Late delivery attracts a penalty of Rs. 1,000 per day."]

def tiny_pdf(lines):
    stream = "BT /F1 10 Tf 40 750 Td " + " ".join(f"({l}) Tj 0 -14 Td" for l in lines) + " ET"
    objects = ["<</Type/Catalog/Pages 2 0 R>>", "<</Type/Pages/Kids[3 0 R]/Count 1>>",
               "<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
               f"<</Length {len(stream)}>>stream\n{stream}\nendstream", "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    out, offsets = "%PDF-1.4\n", []
    for n, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{n} 0 obj{body}endobj\n"
    start = len(out)
    out += f"xref\n0 6\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offsets)
    return (out + f"trailer<</Size 6/Root 1 0 R>>\nstartxref\n{start}\n%%EOF").encode()

class AppTest(unittest.TestCase):
    def setUp(self):
        MODE.clear(); SEEN.clear()
        self.owner = f"user{self.id()[-20:]}"
        self.graph = build_graph()
        chunks = [(n, t) for n, t in enumerate(TEXT)]
        store.save_doc(self.owner, self.id(), "c.pdf", TEXT, chunks, fake_embed(TEXT), 0)
        self.config = {"configurable": {"thread_id": self.id()}}
        self.start = {"owner": self.owner, "doc_id": self.id(), "name": "c.pdf", "role": "Vendor", "stance": "Strict / Protective"}
        store.add_review(self.id(), self.owner, self.id(), "Vendor", "Strict / Protective")

    def decide(self, approve=True, text=None):
        values = self.graph.get_state(self.config).values
        return Command(resume={c["id"]: {"approve": approve, "text": text or c["counter_clause"]} for c in values["clauses"]})

    def test_accounts(self):
        self.assertIsNone(store.register("alice", "long-password-1"))
        self.assertEqual(store.login("alice", "long-password-1"), "alice")
        self.assertIsNone(store.login("alice", "wrong-password"))
        token = store.start_session("alice")
        self.assertEqual(store.session_user(token), "alice")
        store.end_session(token)
        self.assertIsNone(store.session_user(token))

    def test_pdf_ingest(self):
        lines = ["1. Liability", "The liability of the Vendor is unlimited for every loss."] + ["The Client shall pay the fee on time."] * 6
        doc = store.ingest(self.owner, "x.pdf", tiny_pdf(lines))
        self.assertIn("unlimited", " ".join(store.sections(self.owner, doc)))

    def test_revision_and_approval(self):
        MODE["reject_once"] = True
        self.graph.invoke(self.start, self.config)
        values = self.graph.get_state(self.config).values
        self.assertEqual(self.graph.get_state(self.config).next, ("human",))
        revision = [p for p in SEEN if '"previous_rejected_counter_clause"' in p]
        self.assertTrue(revision and "TOO-WEAK" in revision[0])
        critic = next(p for p in SEEN if "independent critic" in p)
        self.assertIn("Strict / Protective", critic)
        self.assertIn('"writer_claims"', critic)
        self.assertTrue(all("INVENTED" not in c["source_ids"] and c["uncertainty"] == "High" for c in values["clauses"]))
        done = self.graph.invoke(self.decide(), self.config)
        self.assertTrue(Path(done["docx"]).exists())
        self.assertTrue(Path(done["docx"]).with_suffix(".json").exists())
        self.assertTrue(build_graph().get_state(self.config).values["docx"])  # checkpoint persisted

    def test_rejection(self):
        self.graph.invoke(self.start, self.config)
        done = self.graph.invoke(self.decide(approve=False, text="edited but rejected"), self.config)
        self.assertTrue(done["docx"])  # rejected edits need no re-check

    def test_edited_proposal_is_reviewed_again(self):
        self.graph.invoke(self.start, self.config)
        before = len(SEEN)
        self.graph.invoke(self.decide(text="My own wording"), self.config)
        state = self.graph.get_state(self.config)
        self.assertEqual(state.next, ("human",))
        self.assertFalse(state.values.get("docx"))
        self.assertTrue(all("independent critic" in p and "My own wording" in p for p in SEEN[before:]))
        done = self.graph.invoke(self.decide(), self.config)
        self.assertEqual({c["decision"]["text"] for c in done["clauses"]}, {"My own wording"})

    def test_retry_after_skipped_clauses(self):
        MODE["skip"] = True
        with self.assertRaises(RuntimeError):
            self.graph.invoke(self.start, self.config)
        self.assertEqual(self.graph.get_state(self.config).next, ("negotiate",))
        MODE.clear()
        self.graph.invoke(None, self.config)
        self.assertEqual(self.graph.get_state(self.config).next, ("human",))
        self.assertEqual(store.review_info(self.owner, self.id()), (self.id(), "Vendor", "Strict / Protective"))

    def test_compliance_agent(self):
        result = compliance.analyse(self.owner, self.id(), "Software / SaaS")
        statuses = [f["status"] for f in result["findings"]]
        self.assertIn("Potential Concern", statuses)
        self.assertIn("Requires Manual Review", statuses)
        self.assertIn("Missing", statuses)
        self.assertGreaterEqual(result["discarded"], 1)
        self.assertFalse(any("1999" in f["explanation"] for f in result["findings"]))
        self.assertTrue(all(f["rule_id"] != "FAKE" and f["rule_id"][:2] != "F_" for f in result["findings"]))
        self.assertEqual(store.sections(self.owner, self.id()), TEXT)  # contract untouched

    def test_rag_and_questions(self):
        hits = store.Retriever().search(TEXT[0])
        self.assertTrue(all(h["similarity"] >= store.MIN_SIMILARITY for h in hits))
        reply = qa.answer(self.owner, self.id(), "Is liability capped?")
        self.assertIn("Unverified citation: S99", reply)
        self.assertEqual(len(store.chat(self.owner, self.id())), 2)

    def test_tools_and_delete(self):
        rows, unlimited = money_map(TEXT)
        self.assertTrue(unlimited and any(r["per_day"] for r in rows))
        clauses = [{"id": "C1", "text": TEXT[0]}, {"id": "C2", "text": "2. Payment under clause 1."}]
        self.assertEqual(local_links(clauses)[0]["kind"], "depends")
        self.assertEqual(store.delete_doc(self.owner, self.id()), [self.id()])
        self.assertFalse(store.has_doc(self.owner, self.id()))

if __name__ == "__main__":
    unittest.main()
