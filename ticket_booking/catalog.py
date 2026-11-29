from datetime import date


_PROVIDERS = {
    "bus": [
        ("RedBus (demo)", 650),
        ("AbhiBus (demo)", 720),
        ("IntrCity (demo)", 840),
    ],
    "train": [
        ("IRCTC (demo)", 480),
        ("ConfirmTkt (demo)", 560),
        ("RailYatri (demo)", 630),
    ],
    "flight": [
        ("IndiGo (demo)", 4200),
        ("Air India (demo)", 5100),
        ("Akasa Air (demo)", 5900),
    ],
}


def get_fare_options(
    mode: str,
    source: str,
    destination: str,
    travel_date: str,
    passengers: int,
) -> list[dict[str, int | str]]:
    """Return clearly illustrative provider prices for the selected journey."""
    if mode not in _PROVIDERS:
        return []
    date.fromisoformat(travel_date)
    if passengers < 1:
        return []

    return [
        {
            "provider": provider,
            "price_per_person": price,
            "total_price": price * passengers,
        }
        for provider, price in _PROVIDERS[mode]
    ]
