import json, threading, urllib.request
from pathlib import Path
from lifeos import daily, reflect, config as C
from lifeos.store import Store
from metaloop import weekly, evals

def test_daily_report(cfg):
    out, opps = daily.run(cfg, "2026-10-26")
    assert out.exists() and "Next action" in out.read_text()
    assert opps[0]["score"] >= opps[-1]["score"]

def test_reflect_adjusts_weights(cfg):
    _, opps = daily.run(cfg, "2026-10-26")
    st = Store(Path(cfg["data_dir"]) / "lifeos.db")
    st.record_outcome("email:e1", 1, 1, "vendor", "thanks!", 0.8)
    st.record_outcome("app_usage:u1", 0, 0)
    ch = reflect.run(cfg)
    assert ch["email"][1] > 1.0 and ch["app_usage"][1] < 1.0
    assert C.load()["source_weights"]["email"] > 1.0

def test_eval_golden(cfg):
    assert evals.golden_precision(cfg) >= 0.66

def test_weekly_gated(cfg):
    daily.run(cfg, "2026-10-26")
    st = Store(Path(cfg["data_dir"]) / "lifeos.db")
    st.record_outcome("calls:k1", 1, 1, "partner", "great", 0.9)
    out, res, base = weekly.run(cfg, "2026-W44")
    assert out.exists() and res
    for p, _, s, d in res:
        assert not (s == "shipped" and d < 0)

def test_api_feedback(cfg):
    from lifeos.api import H
    from http.server import ThreadingHTTPServer
    daily.run(cfg, "2026-10-26")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    u = f"http://127.0.0.1:{srv.server_port}"
    d = json.load(urllib.request.urlopen(u + "/api/opportunities/today")); assert d["opportunities"]
    r = urllib.request.Request(u + "/api/feedback", json.dumps({"opportunity_id": "email:e1", "status": "accepted", "note": "done"}).encode(), {"Content-Type": "application/json"})
    assert urllib.request.urlopen(r).status == 201
    assert Store(Path(cfg["data_dir"]) / "lifeos.db").outcomes()[0]["accepted"] == 1
    srv.shutdown()

def test_api_actions_snooze(cfg):
    from lifeos.api import H
    from http.server import ThreadingHTTPServer
    daily.run(cfg, "2026-10-26")
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    u = f"http://127.0.0.1:{srv.server_port}"
    post = lambda path, body: urllib.request.urlopen(urllib.request.Request(u + path, json.dumps(body).encode(), {"Content-Type": "application/json"})).status
    assert post("/api/actions", {"opportunity_id": "email:e1", "action": "replied"}) == 201
    assert post("/api/feedback", {"opportunity_id": "notes:n1", "status": "snoozed"}) == 201
    assert Store(Path(cfg["data_dir"]) / "lifeos.db").outcomes() == []
    srv.shutdown()

def test_save_never_writes_example_config(tmp_path, monkeypatch):
    src = Path(__file__).resolve().parents[1] / "config/config.example.yaml"
    (tmp_path / "config").mkdir()
    ex = tmp_path / "config/config.example.yaml"; ex.write_bytes(src.read_bytes())
    before = ex.read_bytes()
    monkeypatch.delenv("LIFEOS_CONFIG", raising=False); monkeypatch.chdir(tmp_path)
    assert C.config_path() == Path("config/config.example.yaml")
    c = C.load(); c["source_weights"]["email"] = 1.5
    C.save(c)
    assert ex.read_bytes() == before
    assert C.load(tmp_path / "config/config.yaml")["source_weights"]["email"] == 1.5
    assert C.config_path() == Path("config/config.yaml")
