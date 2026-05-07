from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    rapidapi_key: str
    rapidapi_host: str = "irctc-indian-railway-pnr-status.p.rapidapi.com"
    timeout_seconds: int = 20
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_sender: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    @staticmethod
    def from_env() -> "Settings":
        key = os.getenv("RAPIDAPI_KEY", "").strip()
        host = os.getenv("RAPIDAPI_HOST", "irctc-indian-railway-pnr-status.p.rapidapi.com").strip()
        if not key:
            raise ValueError(
                "RAPIDAPI_KEY is missing. Add it to your .env file or system environment."
            )
        smtp_port_raw = os.getenv("SMTP_PORT", "587").strip()
        smtp_port = int(smtp_port_raw) if smtp_port_raw.isdigit() else 587
        return Settings(
            rapidapi_key=key,
            rapidapi_host=host,
            smtp_host=os.getenv("SMTP_HOST", "").strip(),
            smtp_port=smtp_port,
            smtp_username=os.getenv("SMTP_USERNAME", "").strip(),
            smtp_password=os.getenv("SMTP_PASSWORD", "").strip(),
            smtp_sender=os.getenv("SMTP_SENDER", "").strip(),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", "").strip(),
        )

    def smtp_ready(self) -> bool:
        return all(
            [
                self.smtp_host,
                self.smtp_username,
                self.smtp_password,
                self.smtp_sender,
            ]
        )

    def telegram_ready(self) -> bool:
        return bool(self.telegram_bot_token and self.telegram_chat_id)
