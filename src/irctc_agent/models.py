from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class PNRApiResult:
    raw: dict[str, Any]
    success: bool
    message: str


@dataclass
class SeatStatistics:
    total_passengers: int
    confirmed_count: int
    waiting_count: int
    rac_count: int
    unknown_count: int
    confirmation_rate: float


@dataclass
class AgentResponse:
    pnr: str
    summary: str
    statistics: SeatStatistics
    raw_response: dict[str, Any]
    trend: "TrendStatistics"
    change: "ChangeDetection"


@dataclass
class TrendStatistics:
    checks_count: int
    best_confirmation_rate: float
    latest_confirmation_rate: float
    average_confirmation_rate: float


@dataclass
class ChangeDetection:
    changed: bool
    previous_signature: str | None
    current_signature: str
