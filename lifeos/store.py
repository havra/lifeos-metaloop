import sqlite3, json, datetime as dt
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS opportunities(id TEXT, day TEXT, source TEXT, title TEXT, score REAL, data TEXT, PRIMARY KEY(id, day));
CREATE TABLE IF NOT EXISTS actions(id INTEGER PRIMARY KEY, opp_id TEXT, day TEXT, action TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS outcomes(id INTEGER PRIMARY KEY, opp_id TEXT, accepted INTEGER, success INTEGER, person TEXT, response TEXT, sentiment REAL, ts TEXT);
CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY, week TEXT, title TEXT, status TEXT, eval_delta REAL);
"""

class Store:
    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)
    def add_opportunity(self, day, o):
        self.db.execute("INSERT OR REPLACE INTO opportunities VALUES(?,?,?,?,?,?)",
                        (o["id"], day, o["source"], o["title"], o["score"], json.dumps(o)))
        self.db.execute("INSERT INTO actions(opp_id,day,action,status) VALUES(?,?,?,?)",
                        (o["id"], day, o.get("action", ""), "suggested"))
        self.db.commit()
    def record_outcome(self, opp_id, accepted, success, person="", response="", sentiment=0.0):
        self.db.execute("INSERT INTO outcomes(opp_id,accepted,success,person,response,sentiment,ts) VALUES(?,?,?,?,?,?,?)",
                        (opp_id, int(accepted), int(success), person, response, sentiment, dt.datetime.now().isoformat()))
        self.db.commit()
    def outcomes(self):
        cur = self.db.execute("SELECT o.opp_id, o.accepted, o.success, o.sentiment, p.source FROM outcomes o LEFT JOIN opportunities p ON p.id=o.opp_id")
        return [dict(zip(["opp_id", "accepted", "success", "sentiment", "source"], r)) for r in cur]
    def add_proposal(self, pid, week, title, status, delta):
        self.db.execute("INSERT OR REPLACE INTO proposals VALUES(?,?,?,?,?)", (pid, week, title, status, delta))
        self.db.commit()
    def proposals(self):
        return [dict(zip(["id", "week", "title", "status", "eval_delta"], r)) for r in self.db.execute("SELECT * FROM proposals")]
