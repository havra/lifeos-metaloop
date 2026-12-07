import argparse, json
from pathlib import Path
from lifeos import config as C
from lifeos.store import Store
from . import weekly, evals

def main(argv=None):
    p = argparse.ArgumentParser("metaloop"); sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("weekly"); w.add_argument("--week")
    e = sub.add_parser("eval"); e.add_argument("--min-precision", type=float, default=0.66)
    a = p.parse_args(argv); cfg = C.load()
    if a.cmd == "weekly":
        out, res, _ = weekly.run(cfg, a.week); print(f"wrote {out}"); [print(" ", r) for r in res]
    else:
        m = evals.run_all(cfg, Store(Path(cfg["data_dir"]) / "lifeos.db")); print(json.dumps(m, indent=2))
        if m["opportunity_precision_at_3"] < a.min_precision: raise SystemExit("EVAL FAIL: precision below threshold")
