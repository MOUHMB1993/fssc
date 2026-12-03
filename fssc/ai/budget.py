"""Token estimate, usage log and monthly spending cap.

Prices are per million tokens (USD), entered by hand from the official page. Check them before use:
https://platform.claude.com/docs/en/about-claude/pricing
"""

import sqlite3
from datetime import datetime
from typing import Dict, Tuple

MONTHLY_CAP_USD = 10.0
# model: (input price, output price) per million tokens. To verify on the official page.
PRICES: Dict[str, Tuple[float, float]] = {
    "claude-haiku-5-5": (1.0, 5.0),
}
DEFAULT_MODEL = "claude-haiku-5-5"

SCHEMA = """
CREATE TABLE IF NOT EXISTS api_usage (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    model TEXT NOT NULL,
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    cost_usd REAL NOT NULL,
    purpose TEXT
);
"""


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def estimate_tokens(text: str) -> int:
    """Rough estimate for French text: about 3.5 characters per token. Always an over-estimate."""
    return max(1, int(len(text) / 3.5) + 1)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    price_in, price_out = PRICES[model]
    return input_tokens * price_in / 1_000_000 + output_tokens * price_out / 1_000_000


def spent_this_month(conn: sqlite3.Connection, now: datetime) -> float:
    prefix = now.strftime("%Y-%m")
    row = conn.execute(
        "SELECT COALESCE(SUM(cost_usd), 0) FROM api_usage WHERE created_at LIKE ?", (prefix + "%",)
    ).fetchone()
    return float(row[0])


def can_spend(conn: sqlite3.Connection, estimated_usd: float, now: datetime,
              cap: float = MONTHLY_CAP_USD) -> bool:
    return spent_this_month(conn, now) + estimated_usd <= cap


def record(conn: sqlite3.Connection, model: str, input_tokens: int, output_tokens: int,
           purpose: str, now: datetime) -> float:
    cost = cost_usd(model, input_tokens, output_tokens)
    conn.execute(
        """INSERT INTO api_usage (created_at, model, input_tokens, output_tokens, cost_usd, purpose)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (now.isoformat(timespec="seconds"), model, input_tokens, output_tokens, cost, purpose),
    )
    conn.commit()
    return cost
