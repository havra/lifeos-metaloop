import argparse
from . import config as C, daily, reflect
from .store import Store
from pathlib import Path

def main(argv=None):
    p = argparse.ArgumentParser("lifeos"); sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("daily"); d.add_argument("--day")
    sub.add_parser("reflect")
    sv = sub.add_parser("serve"); sv.add_argument("--port", type=int, default=8787)
    o = sub.add_parser("outcome", help="record how an opportunity went")
    o.add_argument("opp_id"); o.add_argument("--accepted", type=int, default=1); o.add_argument("--success", type=int, default=1)
    o.add_argument("--person", default=""); o.add_argument("--response", default=""); o.add_argument("--sentiment", type=float, default=0.0)
    a = p.parse_args(argv); cfg = C.load()
    if a.cmd == "daily":
        out, opps = daily.run(cfg, a.day); print(f"wrote {out} ({len(opps)} opportunities)")
    elif a.cmd == "reflect":
        for s, (old, new, r) in reflect.run(cfg).items(): print(f"{s}: {old} -> {new} (acceptance {r})")
    elif a.cmd == "serve":
        from .api import serve; serve(port=a.port)
    elif a.cmd == "outcome":
        Store(Path(cfg["data_dir"]) / "lifeos.db").record_outcome(a.opp_id, a.accepted, a.success, a.person, a.response, a.sentiment); print("recorded")
