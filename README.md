# SmartSpend

A personal finance tracker for M-Pesa users in Kenya. Automatically parses M-Pesa SMS messages, categorizes spending, and tracks Fuliza (overdraft) exposure — no manual data entry required.

📱 **Companion app:** [SmartSpendReader](https://github.com/Fresco-Haze/SmartSpendReader) — an Android app that listens for M-Pesa SMS in the background and forwards them here automatically.

## What it does

- **Auto-read M-Pesa transactions** — SMS messages are parsed, categorized, and saved automatically via the [SmartSpendReader](https://github.com/Fresco-Haze/SmartSpendReader) Android companion app, using a token-authenticated API endpoint.
- **Manual SMS entry** — paste an M-Pesa SMS directly for parsing, for anyone not using the Android app.
- **Spending dashboard** — daily/weekly/monthly spend totals, categorized transaction history.
- **Fuliza tracking** — visual status indicator for overdraft (Fuliza) exposure.
- **"Before You Buy" checker** — a quick sanity check before making a purchase, based on current spending patterns.

## How auto-read works

1. The [SmartSpendReader](https://github.com/Fresco-Haze/SmartSpendReader) Android app registers a `BroadcastReceiver` that listens for incoming SMS.
2. When an M-Pesa SMS arrives, it's forwarded via HTTP POST to this backend's `/api/sms` endpoint, authenticated with a per-user API token (generated at `/device`).
3. The backend parses the SMS, extracts amount/type/party/date, auto-categorizes the transaction, and saves it — with duplicate detection to prevent double-counting on retries.
4. The transaction appears on the dashboard immediately, with zero manual input.

## Tech stack

- **Backend:** Python, Flask, SQLAlchemy, SQLite
- **Frontend:** Jinja2 templates, vanilla CSS (dark theme, responsive)
- **Auth:** Session-based login for the web dashboard; token-based auth for the Android ingest endpoint

## Setup

```bash
git clone https://github.com/Fresco-Haze/smartspend.git
cd smartspend
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
python run.py
```

Visit `http://127.0.0.1:5000`, register an account, and log in. To enable auto-read, go to `/device` to generate an API token, then set up [SmartSpendReader](https://github.com/Fresco-Haze/SmartSpendReader) as described below.

## Configuration

Set these environment variables before `python run.py`:

- `SECRET_KEY`: optional. If unset, a random key is generated in `instance/secret_key`
- `DATABASE_URL`: optional, defaults to a local SQLite database
- `FLASK_DEBUG`: set to `1` only for local development, never on a shared network

## Connect your phone

1. Put the phone and PC on the same Wi-Fi.
2. Run `ipconfig` and note the PC's IPv4 address.
3. Copy your token from `/device`.
4. Set the address and token in the app's code, then rebuild it. See the [SmartSpendReader setup](https://github.com/Fresco-Haze/SmartSpendReader#setup).
5. If it can't connect, allow Python through Windows Firewall on private networks.

## Privacy and limits

- Data is stored in a database on the machine running the server.
- Traffic is plain HTTP, so use only a trusted network.
- The parser targets sent, received, Fuliza, airtime and withdrawal messages. Buy Goods ("paid to") messages are not parsed yet.

## Project structure

```
app/
├── models.py           # User, Transaction, UserSettings
├── routes/
│   ├── auth.py          # Login, registration
│   └── transactions.py  # Dashboard, SMS parsing, /api/sms ingest endpoint
├── services/
│   ├── parser.py         # M-Pesa SMS regex parsing
│   └── categorizer.py    # Auto-categorization logic
├── templates/            # Jinja2 templates
└── static/style.css      # Stylesheet
```