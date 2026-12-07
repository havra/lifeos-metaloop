"""Small JSON API for orbit.example.com integration (stdlib only).
GET  /api/health
GET  /api/opportunities/today
GET  /api/reports/daily/latest | /api/reports/weekly/latest
POST /api/feedback {opportunity_id, status: accepted|dismissed|snoozed, note?, person?, sentiment?}
POST /api/actions  {opportunity_id, action, status?}
"""
import json, os, sqlite3, datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from . import config as C
from .store import Store

def _latest(d):
    fs = sorted(Path(d).glob("*.md"))
    return {"name": fs[-1].stem, "markdown": fs[-1].read_text()} if fs else None

class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        b = json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        cfg = C.load(); st = Store(Path(cfg["data_dir"]) / "lifeos.db")
        if self.path == "/api/health": return self._send(200, {"ok": True})
        if self.path == "/api/opportunities/today":
            day = st.db.execute("SELECT max(day) FROM opportunities").fetchone()[0]
            rows = st.db.execute("SELECT data FROM opportunities WHERE day=? ORDER BY score DESC", (day,)).fetchall()
            return self._send(200, {"day": day, "opportunities": [json.loads(r[0]) for r in rows]})
        for kind in ("daily", "weekly"):
            if self.path == f"/api/reports/{kind}/latest":
                return self._send(200, _latest(Path(cfg["reports_dir"]) / kind) or {})
        self._send(404, {"error": "not found"})
    def do_POST(self):
        if self.path == "/api/actions":
            try:
                d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0)))); oid, act = d["opportunity_id"], d["action"]
            except Exception:
                return self._send(400, {"error": "need opportunity_id and action"})
            cfg = C.load(); st = Store(Path(cfg["data_dir"]) / "lifeos.db")
            st.db.execute("INSERT INTO actions(opp_id,day,action,status) VALUES(?,?,?,?)", (oid, dt.date.today().isoformat(), act, d.get("status", "done"))); st.db.commit()
            return self._send(201, {"recorded": oid, "action": act})
        if self.path != "/api/feedback": return self._send(404, {"error": "not found"})
        try:
            d = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            oid, status = d["opportunity_id"], d["status"]; assert status in ("accepted", "dismissed", "snoozed")
        except Exception:
            return self._send(400, {"error": "need opportunity_id and status accepted|dismissed|snoozed"})
        cfg = C.load()
        if status == "snoozed":
            st = Store(Path(cfg["data_dir"]) / "lifeos.db"); st.db.execute("INSERT INTO actions(opp_id,day,action,status) VALUES(?,?,?,?)", (oid, dt.date.today().isoformat(), d.get("note", ""), "snoozed")); st.db.commit()
            return self._send(201, {"recorded": oid, "status": status})
        Store(Path(cfg["data_dir"]) / "lifeos.db").record_outcome(
            oid, status == "accepted", status == "accepted", d.get("person", ""), d.get("note", ""), float(d.get("sentiment", 0)))
        self._send(201, {"recorded": oid, "status": status})
    def log_message(self, *a): pass

def serve(host="0.0.0.0", port=8787):
    ThreadingHTTPServer((host, port), H).serve_forever()
