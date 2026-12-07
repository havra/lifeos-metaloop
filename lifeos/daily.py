import datetime as dt
from pathlib import Path
from . import connectors, ranking
from .store import Store

EFFORT = {1: "5 min", 2: "15 min", 3: "1 h", 4: "half day", 5: "multi-day"}

def run(cfg, day=None):
    day = day or dt.date.today().isoformat()
    signals = [s for c in connectors.build(cfg) for s in c.fetch()]
    opps = ranking.rank(signals, cfg)
    st = Store(Path(cfg["data_dir"]) / "lifeos.db")
    lines = [f"# Opportunities to follow — {day}", "", f"_{len(signals)} signals from {len(cfg['connectors'])} connectors; top {len(opps)} shown._", ""]
    for i, o in enumerate(opps, 1):
        st.add_opportunity(day, o)
        lines += [f"## {i}. {o['title']}  (score {o['score']})",
                  f"- **Why:** {o.get('why', o.get('detail', ''))}",
                  f"- **Evidence:** [{o['source']}] {o.get('detail', '')}",
                  f"- **Next action:** {o.get('action', '')}",
                  f"- **Effort:** {EFFORT.get(o.get('effort', 3), '?')}", ""]
    out = Path(cfg["reports_dir"]) / "daily" / f"{day}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines))
    return out, opps
