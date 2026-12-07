"""Daily self-reflection: nudge source weights toward sources whose opportunities get accepted."""
from pathlib import Path
from .store import Store
from . import config as C

def run(cfg, cfg_path=None, write=True):
    st = Store(Path(cfg["data_dir"]) / "lifeos.db")
    outs = st.outcomes()
    lr = cfg.get("learning_rate", 0.1)
    by = {}
    for o in outs:
        if o["source"]:
            by.setdefault(o["source"], []).append(o["accepted"])
    changes = {}
    for src, acc in by.items():
        rate = sum(acc) / len(acc)
        old = cfg["source_weights"].get(src, 1.0)
        new = round(min(2.0, max(0.2, old + lr * (rate - 0.5) * 2)), 3)
        cfg["source_weights"][src] = new
        changes[src] = (old, new, round(rate, 2))
    if write and changes:
        C.save(cfg, cfg_path)
    return changes
