"""SQLite persistence (Chapter 9). Standard-library only: nothing to install."""
import json
import sqlite3
SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    label      TEXT,
    seed       INTEGER,
    started_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS snapshots (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id     INTEGER NOT NULL,
    day        INTEGER NOT NULL,
    population INTEGER NOT NULL,
    food       INTEGER NOT NULL,
    wood       INTEGER NOT NULL,
    stone      INTEGER NOT NULL,
    houses     INTEGER NOT NULL,
    farms      INTEGER NOT NULL,
    storages   INTEGER NOT NULL,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);
CREATE TABLE IF NOT EXISTS decisions (
id        INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id    INTEGER NOT NULL,
    day       INTEGER NOT NULL,
    agent     TEXT NOT NULL,
    action    TEXT NOT NULL,
    ok        INTEGER NOT NULL,
    summary   TEXT,
    reasoning TEXT,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);
CREATE TABLE IF NOT EXISTS messages (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id   INTEGER NOT NULL,
    day      INTEGER NOT NULL,
    sender   TEXT NOT NULL,
    receiver TEXT NOT NULL,
    kind     TEXT NOT NULL,
    priority TEXT NOT NULL,
    content  TEXT NOT NULL,
    data     TEXT,
    FOREIGN KEY (run_id) REFERENCES runs(run_id)
);
CREATE INDEX IF NOT EXISTS idx_decisions_agent ON decisions(run_id, agent, day);
"""
class Database:
    def __init__(self, path: str = ":memory:", label: str = "run", seed: int = 0):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        cur = self.conn.execute("INSERT INTO runs(label, seed) VALUES (?, ?)", (label, seed))
        self.run_id = cur.lastrowid
        self.conn.commit()
    # ---- writing (always use ? placeholders, never string formatting) ---
    def save_snapshot(self, snap: dict) -> None:
        r, b = snap["resources"], snap["buildings"]
        self.conn.execute(
            "INSERT INTO snapshots(run_id, day, population, food, wood, stone,"
            " houses, farms, storages) VALUES (?,?,?,?,?,?,?,?,?)",
            (self.run_id, snap["day"], snap["population"], r["food"], r["wood"],
             r["stone"], b["house"], b["farm"], b["storage"]))
        self.conn.commit()
    def save_decision(self, row: dict) -> None:
        self.conn.execute(
            "INSERT INTO decisions(run_id, day, agent, action, ok, summary, reasoning)"
            " VALUES (?,?,?,?,?,?,?)",
            (self.run_id, row["day"], row["agent"], row["action"], int(row["ok"]),
             row["summary"], row["reasoning"]))
        self.conn.commit()
    def save_message(self, msg) -> None:
        self.conn.execute(
            "INSERT INTO messages(run_id, day, sender, receiver, kind, priority,"
            " content, data) VALUES (?,?,?,?,?,?,?,?)",
            (self.run_id, msg.day, msg.sender, msg.receiver, msg.kind,
             msg.priority, msg.content, json.dumps(msg.data)))
        self.conn.commit()
    # ---- reading ---
    def recent_decisions(self, agent: str, limit: int = 5):
        cur = self.conn.execute(
            "SELECT day, action, ok, summary FROM decisions"
            " WHERE run_id = ? AND agent = ? ORDER BY day DESC, id DESC LIMIT ?",
            (self.run_id, agent, limit))
        return [dict(r) for r in cur.fetchall()]
    def count(self, table: str) -> int:
        allowed = {"snapshots", "decisions", "messages"}
        if table not in allowed:                  # table names cannot be ? placeholders
            raise ValueError(f"table must be one of {sorted(allowed)}")
        sql = f"SELECT COUNT(*) FROM {table} WHERE run_id = ?"
        return self.conn.execute(sql, (self.run_id,)).fetchone()[0]
    def close(self):
        self.conn.close()