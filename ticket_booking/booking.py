from secrets import token_hex


def create_booking(
    conversation: dict,
    selected_option: dict[str, int | str],
) -> dict[str, int | str]:
    return {
        "booking_id": f"TKT-{token_hex(4).upper()}",
        "source": conversation["source"],
        "destination": conversation["destination"],
        "travel_date": conversation["travel_date"],
        "passengers": conversation["passengers"],
        "mode": conversation["mode"],
        "provider": selected_option["provider"],
        "price_per_person": selected_option["price_per_person"],
        "total_price": selected_option["total_price"],
    }
