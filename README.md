# IRCTC PNR AI Agent

A Python-based AI-style agent that fetches IRCTC PNR status from RapidAPI and computes passenger-level seat confirmation statistics.

## Features

- Fetches live PNR status by 10-digit PNR.
- Computes statistics: total passengers, confirmed seats, RAC seats, waiting list seats, and confirmation rate.
- Stores every check in SQLite and calculates historical trend stats.
- Detects status changes between checks.
- Sends optional email alerts on status changes using SMTP credentials.
- Supports chat mode for natural language prompts such as check PNR 6461250996.
- Prints concise summary and optional raw JSON.
- Uses .env for API key safety.

## Setup

1. Create virtual environment in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

1. Install dependencies.

```bash
pip install -r requirements.txt
```

1. Create .env from .env.example and set your credentials.

```env
RAPIDAPI_KEY=your_real_key
RAPIDAPI_HOST=irctc-indian-railway-pnr-status.p.rapidapi.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password_or_pat
SMTP_SENDER=your_email@gmail.com
```

## Run

Single query:

```bash
python main.py 6461250996
```

With raw API payload:

```bash
python main.py 6461250996 --raw
```

Chat mode:

```bash
python main.py --chat
```

Email alert when status changes:

```bash
python main.py 6461250996 --email-to your_mail@example.com
```

## Data Storage

- Snapshot history is stored in data/pnr_history.db.
- Trend metrics are computed from stored snapshots.

## Notes

- Do not commit .env to Git.
- The parser is resilient to minor response-shape variations in the API.
- For Gmail, use an app password (PAT-style credential), not your account password.
