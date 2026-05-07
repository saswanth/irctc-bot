from __future__ import annotations

import json

from .analytics import (
    build_status_signature,
    build_summary,
    compute_seat_statistics,
    compute_trend_statistics,
)
from .client import IRCTCPNRClient
from .models import AgentResponse, ChangeDetection, TrendStatistics
from .storage import PNRHistoryStore


class IRCTCAgent:
    def __init__(self, client: IRCTCPNRClient, store: PNRHistoryStore | None = None) -> None:
        self.client = client
        self.store = store or PNRHistoryStore()

    def run(self, pnr: str) -> AgentResponse:
        api_result = self.client.get_pnr_status(pnr)
        if not api_result.success:
            raise RuntimeError(f"IRCTC API returned error: {api_result.message}")

        stats = compute_seat_statistics(api_result.raw)
        summary = build_summary(api_result.raw, stats, pnr)
        status_signature = build_status_signature(api_result.raw)

        previous = self.store.get_latest_snapshot(pnr)
        previous_signature = None if not previous else str(previous.get("status_signature", ""))

        self.store.save_snapshot(
            pnr=pnr,
            confirmed_count=stats.confirmed_count,
            rac_count=stats.rac_count,
            waiting_count=stats.waiting_count,
            unknown_count=stats.unknown_count,
            total_passengers=stats.total_passengers,
            confirmation_rate=stats.confirmation_rate,
            status_signature=status_signature,
            raw_json=json.dumps(api_result.raw),
        )

        recent = self.store.get_recent_snapshots(pnr, limit=30)
        trend_raw = compute_trend_statistics(recent)

        change = ChangeDetection(
            changed=bool(previous_signature and previous_signature != status_signature),
            previous_signature=previous_signature,
            current_signature=status_signature,
        )

        trend = TrendStatistics(
            checks_count=int(trend_raw["checks_count"]),
            best_confirmation_rate=float(trend_raw["best_confirmation_rate"]),
            latest_confirmation_rate=float(trend_raw["latest_confirmation_rate"]),
            average_confirmation_rate=float(trend_raw["average_confirmation_rate"]),
        )

        return AgentResponse(
            pnr=pnr,
            summary=summary,
            statistics=stats,
            raw_response=api_result.raw,
            trend=trend,
            change=change,
        )
