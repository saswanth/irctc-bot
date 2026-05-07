from __future__ import annotations

from typing import Any

from .models import SeatStatistics


def _find_passenger_list(raw: dict[str, Any]) -> list[dict[str, Any]]:
    candidates = [
        raw.get("data", {}).get("PassengerStatus"),
        raw.get("data", {}).get("passengerStatus"),
        raw.get("data", {}).get("passengers"),
        raw.get("PassengerStatus"),
        raw.get("passengerStatus"),
        raw.get("passengers"),
    ]
    for item in candidates:
        if isinstance(item, list):
            return [x for x in item if isinstance(x, dict)]
    return []


def _extract_status_text(passenger: dict[str, Any]) -> str:
    keys = [
        "currentStatus",
        "current_status",
        "bookingStatusDetails",
        "currentStatusDetails",
        "status",
        "CurrentStatus",
    ]
    for key in keys:
        value = passenger.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().upper()
    return "UNKNOWN"


def get_passenger_status_list(raw: dict[str, Any]) -> list[str]:
    passengers = _find_passenger_list(raw)
    return [_extract_status_text(passenger) for passenger in passengers]


def compute_seat_statistics(raw: dict[str, Any]) -> SeatStatistics:
    passengers = _find_passenger_list(raw)

    total = len(passengers)
    confirmed = 0
    waiting = 0
    rac = 0
    unknown = 0

    for passenger in passengers:
        status = _extract_status_text(passenger)
        if status.startswith("CNF") or "CONFIRM" in status:
            confirmed += 1
        elif status.startswith("WL") or "WAIT" in status:
            waiting += 1
        elif status.startswith("RAC"):
            rac += 1
        else:
            unknown += 1

    rate = (confirmed / total) if total else 0.0

    return SeatStatistics(
        total_passengers=total,
        confirmed_count=confirmed,
        waiting_count=waiting,
        rac_count=rac,
        unknown_count=unknown,
        confirmation_rate=rate,
    )


def build_status_signature(raw: dict[str, Any]) -> str:
    statuses = get_passenger_status_list(raw)
    return "|".join(statuses)


def build_summary(raw: dict[str, Any], stats: SeatStatistics, pnr: str) -> str:
    data = raw.get("data", {}) if isinstance(raw.get("data", {}), dict) else {}
    train_name = data.get("TrainName") or data.get("trainName") or "Unknown Train"
    train_number = data.get("TrainNo") or data.get("trainNo") or "N/A"
    doj = data.get("DateOfJourney") or data.get("dateOfJourney") or "N/A"

    return (
        f"PNR {pnr} | Train {train_number} - {train_name} | DOJ: {doj} | "
        f"Passengers: {stats.total_passengers}, Confirmed: {stats.confirmed_count}, "
        f"RAC: {stats.rac_count}, Waiting: {stats.waiting_count}, Unknown: {stats.unknown_count}, "
        f"Confirmation rate: {stats.confirmation_rate:.0%}"
    )


def compute_trend_statistics(snapshots: list[dict[str, Any]]) -> dict[str, float | int]:
    if not snapshots:
        return {
            "checks_count": 0,
            "best_confirmation_rate": 0.0,
            "latest_confirmation_rate": 0.0,
            "average_confirmation_rate": 0.0,
        }

    rates = [float(item.get("confirmation_rate", 0.0)) for item in snapshots]
    latest = rates[0]
    return {
        "checks_count": len(snapshots),
        "best_confirmation_rate": max(rates),
        "latest_confirmation_rate": latest,
        "average_confirmation_rate": sum(rates) / len(rates),
    }
