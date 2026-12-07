"""Eval harness. Metrics computed over golden fixtures + live outcome store."""
import json
from pathlib import Path
from lifeos import ranking

def golden_precision(cfg, golden_dir="evals/golden", k=3):
    g = json.loads((Path(golden_dir) / "ranking.json").read_text())
    top = [o["id"] for o in ranking.rank(g["signals"], cfg)[:k]]
    hits = len(set(top) & set(g["expected_top"]))
    return hits / k

def outcome_metrics(outcomes, proposals):
    n = len(outcomes) or 1
    acc = sum(o["accepted"] for o in outcomes) / n
    succ = sum(o["success"] for o in outcomes) / n
    sent = sum(o["sentiment"] or 0 for o in outcomes) / n
    pn = [p for p in proposals if p["status"] in ("shipped", "rejected")]
    pacc = (sum(p["status"] == "shipped" for p in pn) / len(pn)) if pn else 0.0
    return {"opportunity_acceptance": round(acc, 3), "action_success": round(succ, 3),
            "response_sentiment": round(sent, 3), "proposal_acceptance": round(pacc, 3)}

def run_all(cfg, store, golden_dir="evals/golden"):
    m = outcome_metrics(store.outcomes(), store.proposals())
    m["opportunity_precision_at_3"] = round(golden_precision(cfg, golden_dir), 3)
    return m

def regressed(before, after, tol=0.0):
    keys = ["opportunity_precision_at_3"]
    return any(after[k] < before[k] - tol for k in keys)
