"""Deterministic tool-using assistant with TF-IDF retrieval on synthetic inspections."""
import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data" / "inspections.json"
STOP = set("a an the of with in on for to and or is are what which show me tell about list any find please road roads inspection inspections".split())

def tokens(value):
    return [t for t in re.findall(r"[a-z0-9]+", value.lower()) if t not in STOP]

def load_records(path=DATA):
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    ids = set()
    for item in items:
        if item["id"] in ids or item["condition"] not in range(1, 6) or item["traffic"] not in range(1, 6) or item["status"] not in ("Open", "Closed"):
            raise ValueError("Invalid inspection: " + item["id"])
        ids.add(item["id"])
    return items

def risk(record):
    # Illustrative weights only, not an engineering standard.
    return 3 * (6 - record["condition"]) + 2 * record["traffic"]

def public_record(record):
    return {**record, "score": risk(record)}

class Agent:
    def __init__(self, records=None):
        self.records = load_records() if records is None else records
        self.docs = [Counter(tokens(" ".join(str(r[k]) for k in ("id", "road", "type", "notes", "status")))) for r in self.records]
        self.idf = {word: math.log((len(self.docs)+1)/(1+sum(word in d for d in self.docs)))+1
                    for word in set().union(*(d.keys() for d in self.docs))}
        self.vectors = [self.vector(d) for d in self.docs]

    def vector(self, counts):
        v = {w: n * self.idf.get(w, 0) for w, n in counts.items()}
        norm = math.sqrt(sum(x*x for x in v.values()))
        return {w: x/norm for w, x in v.items()} if norm else {}

    def search(self, query, limit=3):
        q = self.vector(Counter(tokens(query)))
        ranked = [(sum(q.get(w, 0)*x for w, x in v.items()), r)
                  for r, v in zip(self.records, self.vectors)]
        ranked.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
        return [r for score, r in ranked if score > 0][:limit]

    def queue(self):
        return sorted((r for r in self.records if r["status"] == "Open"),
                      key=lambda r: (-risk(r), r["id"]))

    def ask(self, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 500:
            raise ValueError("Enter a question between 1 and 500 characters.")
        q = question.lower()
        ids = re.findall(r"\bp-\d+\b", q)
        if ids:
            rows = [r for r in self.records if r["id"].lower() in ids]
            tool = "asset_lookup"
            answer = (" ".join(f'{r["id"]} ({r["road"]}): {r["notes"]} Status: {r["status"]}.' for r in rows)
                      if rows else "No matching inspection ID was found.")
        elif re.search(r"\b(priority|priorities|prioritize|urgent|urgency|highest|rank|queue|worst)\b", q):
            rows = self.queue()[:3]
            tool = "priority_queue"
            answer = ("Illustrative top open inspections: " + "; ".join(
                f'{r["id"]} ({r["road"]}, score {risk(r)}/25)' for r in rows)
                + ". Scores combine condition and traffic; verify with a qualified engineer." if rows else "No open inspections.")
        elif re.search(r"\b(summary|summarize|overview|dashboard|statistics)\b", q):
            rows = self.records
            tool = "dataset_summary"
            n = len(rows)
            opened = sum(r["status"] == "Open" for r in rows)
            answer = f"{n} synthetic inspections: {opened} open and {n-opened} closed. Mean condition: {sum(r['condition'] for r in rows)/n:.2f}/5." if n else "No inspections available."
        else:
            rows = self.search(q)
            tool = "tfidf_retrieval"
            answer = ("Related inspection evidence: " + " ".join(f'{r["id"]}: {r["notes"]}' for r in rows)
                      if rows else "No relevant evidence was found in the sample dataset. Try a road name, defect, or inspection ID.")
        return {"answer": answer, "tool": tool, "sources": [public_record(r) for r in rows]}
