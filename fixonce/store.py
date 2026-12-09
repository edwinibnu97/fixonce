"""SQLite store: tickets, live event feed, per-ticket metrics."""
import json
import sqlite3
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
  id TEXT PRIMARY KEY, customer TEXT, channel TEXT, subject TEXT, body TEXT,
  category TEXT, status TEXT, assignee TEXT, resolution TEXT,
  tokens_meko INTEGER, tokens_baseline INTEGER, created_at REAL, resolved_at REAL
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, agent TEXT, kind TEXT,
  text TEXT, data TEXT
);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""


class Store:
    def __init__(self, path="fixonce.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.executescript(SCHEMA)
        self.db.commit()

    def add_ticket(self, tid, customer, channel, subject, body):
        self.db.execute(
            "INSERT OR REPLACE INTO tickets (id, customer, channel, subject, body, status, created_at)"
            " VALUES (?,?,?,?,?,'open',?)",
            (tid, customer, channel, subject, body, time.time()))
        self.db.commit()

    def update_ticket(self, tid, **kw):
        sets = ", ".join(f"{k}=?" for k in kw)
        self.db.execute(f"UPDATE tickets SET {sets} WHERE id=?", (*kw.values(), tid))
        self.db.commit()

    def get_ticket(self, tid):
        r = self.db.execute("SELECT * FROM tickets WHERE id=?", (tid,)).fetchone()
        if not r:
            return None
        cols = [c[0] for c in self.db.execute("SELECT * FROM tickets LIMIT 0").description]
        return dict(zip(cols, r))

    def list_tickets(self):
        cols = [c[0] for c in self.db.execute("SELECT * FROM tickets LIMIT 0").description]
        rows = self.db.execute("SELECT * FROM tickets ORDER BY created_at").fetchall()
        return [dict(zip(cols, r)) for r in rows]

    def log(self, agent, kind, text, data=None):
        self.db.execute("INSERT INTO events (ts, agent, kind, text, data) VALUES (?,?,?,?,?)",
                        (time.time(), agent, kind, text, json.dumps(data or {})))
        self.db.commit()

    def events(self, since=0, limit=200):
        rows = self.db.execute(
            "SELECT ts, agent, kind, text, data FROM events WHERE id>? ORDER BY id DESC LIMIT ?",
            (since, limit)).fetchall()
        return [{"ts": r[0], "agent": r[1], "kind": r[2], "text": r[3],
                 "data": json.loads(r[4] or "{}")} for r in rows]

    def event_count(self):
        return self.db.execute("SELECT COUNT(*) FROM events").fetchone()[0]

    def set_meta(self, k, v):
        self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (k, v))
        self.db.commit()

    def get_meta(self, k):
        r = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return r[0] if r else None

    def clear(self):
        self.db.execute("DELETE FROM tickets")
        self.db.execute("DELETE FROM events")
        self.db.execute("DELETE FROM meta")
        self.db.commit()
