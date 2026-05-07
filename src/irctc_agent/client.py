from __future__ import annotations

from typing import Any

import requests

from .config import Settings
from .models import PNRApiResult


class IRCTCPNRClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def get_pnr_status(self, pnr: str) -> PNRApiResult:
        pnr = pnr.strip()
        if not pnr.isdigit() or len(pnr) != 10:
            raise ValueError("PNR must be a 10-digit number.")

        url = f"https://{self.settings.rapidapi_host}/getPNRStatus/{pnr}"
        headers = {
            "Content-Type": "application/json",
            "x-rapidapi-host": self.settings.rapidapi_host,
            "x-rapidapi-key": self.settings.rapidapi_key,
        }

        response = requests.get(url, headers=headers, timeout=self.settings.timeout_seconds)
        response.raise_for_status()

        data: dict[str, Any] = response.json()

        success = bool(data.get("success", True))
        message = str(data.get("message", "OK"))
        return PNRApiResult(raw=data, success=success, message=message)
