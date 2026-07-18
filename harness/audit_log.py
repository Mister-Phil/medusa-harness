import sqlite3
import time
import uuid
from dataclasses import dataclass
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS gate_events (
    id TEXT PRIMARY KEY,
    timestamp REAL NOT NULL,
    tool_name TEXT NOT NULL,
    decision TEXT NOT NULL,
    params_json TEXT,
    approved_by TEXT,
    approved_at REAL
);
"""

@dataclass
class GateEvent:
    id: str
    timestamp: float
    tool_name: str
    decision: str
    params_json: str
    approved_by: Optional[str] = None
    approved_at: Optional[float] = None

class AuditLog:
    def __init__(self, db_path: str = "medusa_audit.db"):
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(SCHEMA)
        self._conn.commit()

    def record(self, tool_name: str, decision: str, params_json: str = "{}") -> str:
        event_id = str(uuid.uuid4())
        self._conn.execute(
            "INSERT INTO gate_events (id, timestamp, tool_name, decision, params_json) "
            "VALUES (?, ?, ?, ?, ?)",
            (event_id, time.time(), tool_name, decision, params_json),
        )
        self._conn.commit()
        return event_id

    def mark_approved(self, event_id: str, approved_by: str):
        self._conn.execute(
            "UPDATE gate_events SET approved_by = ?, approved_at = ? WHERE id = ?",
            (approved_by, time.time(), event_id),
        )
        self._conn.commit()

    def blocked_count(self, since: Optional[float] = None) -> int:
        query = "SELECT COUNT(*) FROM gate_events WHERE decision = 'denied'"
        params = ()
        if since:
            query += " AND timestamp >= ?"
            params = (since,)
        return self._conn.execute(query, params).fetchone()[0]

    def pending_count(self) -> int:
        return self._conn.execute(
            "SELECT COUNT(*) FROM gate_events WHERE decision = 'pending_human' "
            "AND approved_by IS NULL"
        ).fetchone()[0]

    def recent(self, limit: int = 10) -> list:
        rows = self._conn.execute(
            "SELECT id, timestamp, tool_name, decision, params_json, approved_by "
            "FROM gate_events ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return rows

    def close(self):
        self._conn.close()
