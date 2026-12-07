import copy, datetime as dt, json
from pathlib import Path
from lifeos.store import Store
from lifeos import connectors, llm
from . import evals

CANDIDATES = [
    # (id, title, trigger(source stats) , config mutation, rationale)
    ("boost-people", "Weight relationship signals higher", lambda s: s["people_accept"] > s["overall_accept"],
     lambda c: c["weights"].__setitem__("relationship", round(c["weights"]["relationship"] + 0.25, 2)),
     "Opportunities involving a person are accepted more often than average."),
    ("effort-penalty", "Penalise high-effort items more", lambda s: s["high_effort_dismiss"] > 0.5,
     lambda c: c["weights"].__setitem__("effort_penalty", round(c["weights"]["effort_penalty"] + 0.25, 2)),
     "Most high-effort suggestions get dismissed."),
    ("infra-connector-live", "Implement live Netdata/Grafana infra connector", lambda s: s["sources"].get("infra", 0) > 0,
     None, "Infra signals appear in fixtures; a live connector would make them real-time."),
    ("followup-drafts", "Auto-draft follow-up messages for accepted email/call items", lambda s: s["people_accept"] > 0.5,
     None, "Accepted people-items need a drafted reply; drafting saves time (human approves send)."),
]

def week_id(d=None):
    y, w, _ = (d or dt.date.today()).isocalendar(); return f"{y}-W{w:02d}"

def stats(store, signals):
    outs = store.outcomes(); n = len(outs) or 1
    rows = {r[0]: json.loads(r[1]) for r in store.db.execute("SELECT id, data FROM opportunities")}
    ppl = [o for o in outs if rows.get(o["opp_id"], {}).get("person")]
    he = [o for o in outs if rows.get(o["opp_id"], {}).get("effort", 3) >= 4]
    src = {}
    for s in signals: src[s["source"]] = src.get(s["source"], 0) + 1
    return {"overall_accept": sum(o["accepted"] for o in outs) / n,
            "people_accept": (sum(o["accepted"] for o in ppl) / len(ppl)) if ppl else 0,
            "high_effort_dismiss": (sum(1 - o["accepted"] for o in he) / len(he)) if he else 0,
            "sources": src, "outcomes": len(outs)}

def run(cfg, week=None, save_cfg=None, golden_dir="evals/golden"):
    week = week or week_id()
    store = Store(Path(cfg["data_dir"]) / "lifeos.db")
    signals = [s for c in connectors.build(cfg) for s in c.fetch()]
    st = stats(store, signals)
    base = evals.run_all(cfg, store, golden_dir)
    pdir = Path(cfg["proposals_dir"]) / week; pdir.mkdir(parents=True, exist_ok=True)
    results = []
    for pid, title, trig, mut, why in CANDIDATES:
        if not trig(st): continue
        status, after = "proposed", base
        if mut:
            trial = copy.deepcopy(cfg); mut(trial)
            after = evals.run_all(trial, store, golden_dir)
            if evals.regressed(base, after): status = "rejected"
            else:
                status = "shipped"; mut(cfg)
        delta = round(after["opportunity_precision_at_3"] - base["opportunity_precision_at_3"], 3)
        store.add_proposal(f"{week}:{pid}", week, title, status, delta)
        (pdir / f"{pid}.md").write_text(f"# {title}\n\n- **Status:** {status}\n- **Rationale:** {why}\n"
            f"- **Eval gate:** precision@3 {base['opportunity_precision_at_3']} -> {after['opportunity_precision_at_3']} (delta {delta})\n"
            f"- **Kind:** {'config change (auto-ship if no regression)' if mut else 'new functionality (needs implementation PR; ships only if evals do not regress)'}\n")
        results.append((pid, title, status, delta))
    if save_cfg is not False and any(r[2] == "shipped" for r in results):
        from lifeos import config as C; C.save(cfg, save_cfg)
    summary = llm.complete(f"Summarise this week's LifeOS stats: {st}", "Deterministic summary (no LLM configured).")
    lines = [f"# MetaLoop weekly reflection — {week}", "", summary, "", "## Activity", f"- signals by source: {st['sources']}",
             f"- outcomes recorded: {st['outcomes']}", "", "## Eval metrics (baseline)"] + [f"- {k}: {v}" for k, v in base.items()] + \
            ["", "## Proposals"] + [f"- [{s}] {t} (Δprecision {d}) — proposals/{week}/{p}.md" for p, t, s, d in results] + \
            ["", "## What to improve next", "- Replace fixture connectors with live ones, starting with highest-acceptance sources.",
             "- Grow golden set from real accepted/dismissed feedback."]
    out = Path(cfg["reports_dir"]) / "weekly" / f"{week}.md"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines)); return out, results, base
