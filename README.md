# Ticket Booking Assistance Chatbot

A Streamlit-based conversational demo for comparing and booking bus, train, and flight journeys. It provides a guided chat interface, a live journey dashboard, and session-only booking confirmation.

> **Demo notice:** The fares and provider names are sample data, not live availability or quotes. Confirmed bookings exist only in the current Streamlit session and are not sent to a travel provider.

## Features

- Guides the user through departure city, destination city, travel date, passenger count, and travel mode.
- Supports bus, train, and flight fare options.
- Calculates total fares by multiplying the provider's per-passenger price by the passenger count.
- Accepts fare selection by displayed number or provider name.
- Creates a unique `TKT-` booking ID after confirmation.
- Supports cancellation before confirmation and restarts through the sidebar.
- Displays current journey details and booking status in a dashboard.
- Uses Gemini only for general questions; Gemini cannot confirm or alter the booking flow.

## Booking flow

The chatbot advances through these steps:

1. Enter a source city.
2. Enter a different destination city.
3. Enter a travel date in `YYYY-MM-DD` format. Today and future dates are accepted.
4. Enter 1 to 20 passengers.
5. Choose `bus`, `train`, or `flight`.
6. Choose a fare by option number or provider name.
7. Reply `yes`/`confirm`/`book` to confirm or `no`/`cancel` to cancel.

Example:

```text
Delhi
Mumbai
2026-12-15
2
flight
1
yes
```

The app validates invalid or out-of-order answers while keeping the conversation at the current step.

## Gemini assistance

Gemini is optional. Messages containing `?` or the exact help commands `help` or `?` are sent to Gemini with:

- The current booking step.
- Instructions not to claim live availability or prices.
- Instructions not to confirm, cancel, or alter a booking.

If the API key is missing or Gemini returns an error, the app continues to use its local booking flow.

## Requirements

- Python 3.10 or later
- Streamlit 1.40 or later
- Google Gen AI SDK 1.0 or later

Install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

For macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configure Gemini

Gemini may be configured with an environment variable:

```powershell
$env:GEMINI_API_KEY = "your-gemini-api-key"
```

```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

Alternatively, add it to `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
```

The `.env.example` file shows the environment variable name. The application does not load `.env` automatically; set the variable in the shell or use Streamlit secrets. Never commit API keys.

If no key is configured, the full local booking flow remains available and Gemini help is disabled.

## Run the application

```powershell
python -m streamlit run app.py
```

Streamlit will print a local URL, normally `http://localhost:8501`.

To display a QR code or open a local network server, use:

```powershell
python -m streamlit run app.py --browser.serverAddress=localhost
```

The default Streamlit command is sufficient for local use.

## Project structure

```text
.
├── app.py                         # Streamlit chat UI and session state
├── requirements.txt               # Streamlit and Google Gen AI dependencies
├── .env.example                   # Gemini environment variable template
├── .gitignore                     # Local environment and cache exclusions
├── ticket_booking/
│   ├── __init__.py                # Package marker
│   ├── booking.py                 # Booking records and ticket ID generation
│   ├── catalog.py                 # Illustrative fares by travel mode
│   ├── conversation.py            # Conversation state, prompts, and validation
│   └── gemini_assistant.py        # Optional Gemini question handling
└── tests/
    └── test_conversation.py       # Conversation and fare unit tests
```

## Module overview

- `app.py` initializes Streamlit session state, renders the chat and journey dashboard, handles sidebar restarts, and routes help questions to Gemini.
- `ticket_booking/conversation.py` owns the state-machine steps and validates cities, dates, passenger count, mode, fare selection, confirmation, and cancellation.
- `ticket_booking/catalog.py` provides three illustrative providers and per-passenger prices for each travel mode.
- `ticket_booking/booking.py` creates the ticket summary and a random `TKT-` booking ID.
- `ticket_booking/gemini_assistant.py` creates a Gemini client and asks for a concise general answer.
- `tests/test_conversation.py` tests invalid input, confirmation totals, cancellation, and passenger-based fare totals.

## Tests

Run the unit tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- Rejected empty, invalid, and duplicate source/destination values.
- Future-date validation.
- Passenger and travel mode flow.
- Ticket creation and expected totals.
- Cancellation without ticket creation.
- Fare scaling with passenger count.

## Team ownership suggestions

For a multi-person project, work can be divided along the module boundaries:

| Contributor | Suggested ownership |
| --- | --- |
| Member 1 | Streamlit layout and session handling in `app.py` |
| Member 2 | Conversation state and validation in `ticket_booking/conversation.py` |
| Member 3 | Fare catalog and future live-price integrations in `ticket_booking/catalog.py` |
| Member 4 | Booking records, Gemini integration, and tests |

These are development suggestions, not repository access roles.
