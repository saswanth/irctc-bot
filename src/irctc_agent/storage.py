from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


class PNRHistoryStore:
    def __init__(self, db_path: str = "data/pnr_history.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pnr_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pnr TEXT NOT NULL,
                    checked_at TEXT NOT NULL,
                    confirmed_count INTEGER NOT NULL,
                    rac_count INTEGER NOT NULL,
                    waiting_count INTEGER NOT NULL,
                    unknown_count INTEGER NOT NULL,
                    total_passengers INTEGER NOT NULL,
                    confirmation_rate REAL NOT NULL,
                    status_signature TEXT NOT NULL,
                    raw_json TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_pnr_checked_at
                ON pnr_snapshots(pnr, checked_at DESC)
                """
            )

    def save_snapshot(
        self,
        *,
        pnr: str,
        confirmed_count: int,
        rac_count: int,
        waiting_count: int,
        unknown_count: int,
        total_passengers: int,
        confirmation_rate: float,
        status_signature: str,
        raw_json: str,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO pnr_snapshots (
                    pnr,
                    checked_at,
                    confirmed_count,
                    rac_count,
                    waiting_count,
                    unknown_count,
                    total_passengers,
                    confirmation_rate,
                    status_signature,
                    raw_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pnr,
                    _utc_now(),
                    confirmed_count,
                    rac_count,
                    waiting_count,
                    unknown_count,
                    total_passengers,
                    confirmation_rate,
                    status_signature,
                    raw_json,
                ),
            )

    def get_latest_snapshot(self, pnr: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT *
                FROM pnr_snapshots
                WHERE pnr = ?
                ORDER BY checked_at DESC, id DESC
                LIMIT 1
                """,
                (pnr,),
            ).fetchone()
            return dict(row) if row else None

    def get_previous_snapshot(self, pnr: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT *
                FROM pnr_snapshots
                WHERE pnr = ?
                ORDER BY checked_at DESC, id DESC
                LIMIT 1 OFFSET 1
                """,
                (pnr,),
            ).fetchone()
            return dict(row) if row else None

    def get_recent_snapshots(self, pnr: str, limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM pnr_snapshots
                WHERE pnr = ?
                ORDER BY checked_at DESC, id DESC
                LIMIT ?
                """,
                (pnr, limit),
            ).fetchall()
            return [dict(r) for r in rows]
