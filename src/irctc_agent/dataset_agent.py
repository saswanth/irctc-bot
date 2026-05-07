from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from .models import AgentResponse, ChangeDetection, SeatStatistics, TrendStatistics


@dataclass
class DatasetInsights:
    similar_records: int
    expected_confirmation_rate: float
    waitlist_to_confirm_rate: float


class DatasetIRCTCAgent:
    def __init__(self, dataset_path: str = "Railway Ticket Confirmation.csv") -> None:
        self.dataset_path = Path(dataset_path)
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.dataset_path}")
        self.df = pd.read_csv(self.dataset_path)
        self._validate_columns()
        self.df["PNR Number"] = self.df["PNR Number"].astype(str).str.strip().str.upper()

    def _validate_columns(self) -> None:
        required = {
            "PNR Number",
            "Train Number",
            "Date of Journey",
            "Class of Travel",
            "Quota",
            "Source Station",
            "Destination Station",
            "Current Status",
            "Confirmation Status",
            "Number of Passengers",
            "Waitlist Position",
            "Train Type",
        }
        missing = required.difference(set(self.df.columns))
        if missing:
            raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    def _normalize_pnr(self, pnr: str) -> str:
        pnr = str(pnr).strip().upper()
        if pnr.isdigit() and len(pnr) == 10:
            return f"PNR{pnr}"
        return pnr

    def _find_record(self, pnr: str) -> pd.Series:
        normalized = self._normalize_pnr(pnr)
        matches = self.df[self.df["PNR Number"] == normalized]
        if matches.empty:
            raise ValueError(f"PNR not found in dataset: {pnr}")
        return matches.iloc[0]

    @staticmethod
    def _to_int(value: Any, default: int = 0) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    def _compute_seat_statistics(self, row: pd.Series) -> SeatStatistics:
        total = max(1, self._to_int(row.get("Number of Passengers"), 1))
        status = str(row.get("Current Status", "UNKNOWN")).strip().upper()

        confirmed = total if "CONFIRM" in status else 0
        rac = total if status.startswith("RAC") else 0
        waiting = total if "WAIT" in status or status.startswith("WL") else 0
        unknown = 0 if (confirmed or rac or waiting) else total

        return SeatStatistics(
            total_passengers=total,
            confirmed_count=confirmed,
            waiting_count=waiting,
            rac_count=rac,
            unknown_count=unknown,
            confirmation_rate=(confirmed / total),
        )

    @staticmethod
    def _is_confirmed(value: Any) -> int:
        text = str(value).strip().upper()
        return 1 if text == "CONFIRMED" else 0

    def _similar_journeys(self, row: pd.Series) -> pd.DataFrame:
        similar = self.df[
            (self.df["Class of Travel"] == row["Class of Travel"])
            & (self.df["Quota"] == row["Quota"])
            & (self.df["Train Type"] == row["Train Type"])
        ].copy()
        similar["_confirmed"] = similar["Confirmation Status"].apply(self._is_confirmed)
        similar["_waitlisted"] = similar["Current Status"].astype(str).str.upper().str.contains("WAIT|WL", regex=True)
        return similar

    def _build_insights(self, row: pd.Series) -> DatasetInsights:
        similar = self._similar_journeys(row)
        if similar.empty:
            return DatasetInsights(similar_records=0, expected_confirmation_rate=0.0, waitlist_to_confirm_rate=0.0)

        waitlisted = similar[similar["_waitlisted"]]
        waitlist_confirm = 0.0
        if not waitlisted.empty:
            waitlist_confirm = float(waitlisted["_confirmed"].mean())

        return DatasetInsights(
            similar_records=len(similar),
            expected_confirmation_rate=float(similar["_confirmed"].mean()),
            waitlist_to_confirm_rate=waitlist_confirm,
        )

    def run(self, pnr: str) -> AgentResponse:
        row = self._find_record(pnr)
        stats = self._compute_seat_statistics(row)
        insights = self._build_insights(row)

        summary = (
            f"PNR {row['PNR Number']} | Train {row['Train Number']} | "
            f"{row['Source Station']} to {row['Destination Station']} | "
            f"Status: {row['Current Status']} | Confirmation: {row['Confirmation Status']} | "
            f"AI expected confirmation for similar journeys: {insights.expected_confirmation_rate:.0%}"
        )

        trend = TrendStatistics(
            checks_count=insights.similar_records,
            best_confirmation_rate=1.0 if insights.similar_records else 0.0,
            latest_confirmation_rate=stats.confirmation_rate,
            average_confirmation_rate=insights.expected_confirmation_rate,
        )

        signature = f"{row['Current Status']}|{row['Confirmation Status']}"
        change = ChangeDetection(changed=False, previous_signature=None, current_signature=signature)

        return AgentResponse(
            pnr=str(row["PNR Number"]),
            summary=summary,
            statistics=stats,
            raw_response=row.to_dict(),
            trend=trend,
            change=change,
        )

    def pnr_options(self, limit: int = 100) -> list[str]:
        return self.df["PNR Number"].head(limit).tolist()

    def global_overview(self) -> dict[str, Any]:
        confirmed = self.df["Confirmation Status"].apply(self._is_confirmed)
        return {
            "total_records": int(len(self.df)),
            "overall_confirmation_rate": float(confirmed.mean()) if len(confirmed) else 0.0,
            "confirmed_records": int(confirmed.sum()),
            "not_confirmed_records": int(len(self.df) - confirmed.sum()),
        }

    def status_distribution(self) -> pd.DataFrame:
        dist = self.df["Current Status"].astype(str).str.strip().value_counts().reset_index()
        dist.columns = ["Status", "Count"]
        return dist

    def class_confirmation_rate(self) -> pd.DataFrame:
        grouped = self.df.copy()
        grouped["Confirmed"] = grouped["Confirmation Status"].apply(self._is_confirmed)
        out = grouped.groupby("Class of Travel", as_index=False)["Confirmed"].mean()
        out["Confirmation Rate"] = out["Confirmed"]
        return out[["Class of Travel", "Confirmation Rate"]].sort_values("Confirmation Rate", ascending=False)

    def quota_confirmation_rate(self) -> pd.DataFrame:
        grouped = self.df.copy()
        grouped["Confirmed"] = grouped["Confirmation Status"].apply(self._is_confirmed)
        out = grouped.groupby("Quota", as_index=False)["Confirmed"].mean()
        out["Confirmation Rate"] = out["Confirmed"]
        return out[["Quota", "Confirmation Rate"]].sort_values("Confirmation Rate", ascending=False)

    def similar_records(self, pnr: str, limit: int = 20) -> pd.DataFrame:
        row = self._find_record(pnr)
        similar = self._similar_journeys(row)
        cols = [
            "PNR Number",
            "Train Number",
            "Class of Travel",
            "Quota",
            "Current Status",
            "Confirmation Status",
            "Waitlist Position",
        ]
        return similar[cols].head(limit)
