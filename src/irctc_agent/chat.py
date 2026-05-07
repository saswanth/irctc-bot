from __future__ import annotations

import re


def extract_pnr_from_text(text: str) -> str | None:
    match = re.search(r"\b(\d{10})\b", text)
    if not match:
        return None
    return match.group(1)
