"""Append-only audit trail for human decisions on evidence (confirm, reject, second confirmation).

Identity: this is an individual-use, single-computer installation. No user account exists.
The operator name comes from the environment variable FSSC_OPERATOR if set. Otherwise it is
recorded as 'opérateur non configuré', so that the log never invents a person's identity.
This is NOT authentication: anyone with access to the computer can set any name.
"""

import os
import sqlite3
from datetime import datetime

NOT_CONFIGURED = "opérateur non configuré"

SCHEMA = """CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    operator TEXT NOT NULL,
    action TEXT NOT NULL,
    entity TEXT NOT NULL,
    entity_id INTEGER,
    detail TEXT)"""


def operator() -> str:
    name = os.environ.get("FSSC_OPERATOR", "").strip()
    return name or NOT_CONFIGURED


def log_action(conn: sqlite3.Connection, action: str, entity: str, entity_id: int,
               detail: str = "", commit: bool = False) -> None:
    """Insert one audit row. Call inside the same transaction as the change it records."""
    conn.execute(SCHEMA)
    conn.execute(
        """INSERT INTO audit_log (created_at, operator, action, entity, entity_id, detail)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (datetime.now().isoformat(timespec="seconds"), operator(), action, entity, entity_id, detail),
    )
    if commit:
        conn.commit()
