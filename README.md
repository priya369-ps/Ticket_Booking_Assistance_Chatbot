# Ticket Booking Assistance Chatbot

A Streamlit dashboard with a conversational ticket-booking demo for bus, train, and flight journeys. The booking steps work without an API key; Gemini is optional and answers general questions without controlling booking decisions.

> **Demo notice:** Prices and travel agencies are sample data, not live availability or quotes. Bookings are held in the current Streamlit session and are not sent to a travel provider.

## Features

- Guided prompts for source, destination, travel date, passenger count, and travel mode.
- Sample fare comparisons across three providers for each mode.
- Booking confirmation, cancellation, and a generated ticket ID with a journey summary.
- Optional Gemini assistance for questions during the booking flow.
- Dashboard showing the current journey and booking status.

## Run locally

Requires Python 3.10 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-gemini-api-key"
python -m streamlit run app.py
```

On macOS/Linux, activate the environment with `source .venv/bin/activate` and set the key with `export GEMINI_API_KEY="your-gemini-api-key"`.

If PowerShell says `streamlit` is not recognized, use `python -m streamlit run app.py` from the activated environment. If Streamlit is not installed for that Python, run `python -m pip install -r requirements.txt` first.

The app also reads `GEMINI_API_KEY` from `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

Do not commit API keys. If no key is configured, the booking flow remains available and Gemini help is disabled.

Enter the travel date as `YYYY-MM-DD` and passenger count as a number from 1 to 20. Choose a fare by its number or provider name, then confirm or cancel.

## Project structure

```text
.
├── app.py                         # Streamlit dashboard and chat UI
├── ticket_booking/
│   ├── __init__.py
│   ├── booking.py                 # Booking record and ticket ID generation
│   ├── catalog.py                 # Demo fare options by travel mode
│   ├── conversation.py            # Booking conversation state and validation
│   └── gemini_assistant.py        # Optional Gemini API integration
├── tests/
│   └── test_conversation.py       # Booking flow tests
├── .env.example                   # Environment variable name (no real key)
├── .gitignore
└── requirements.txt
```

## Suggested team ownership

For a multi-person project, split work by module and agree on the conversation state and fare-option shape before parallel changes:

| Contributor | Suggested ownership |
| --- | --- |
| Team member 1 | `app.py` — Streamlit layout, dashboard, and chat presentation |
| Team member 2 | `ticket_booking/conversation.py` — prompts, validation, and booking flow |
| Team member 3 | `ticket_booking/catalog.py` and later live fare integrations |
| Team member 4 | `ticket_booking/booking.py`, `ticket_booking/gemini_assistant.py`, and tests |
| Everyone | Review changes and update this README when behavior or setup changes |

These are collaboration suggestions, not separate user accounts or access controls.

## Tests

```powershell
python -m unittest discover -s tests
```
