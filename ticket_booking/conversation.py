import re
from datetime import date
from typing import Callable


_MAX_PASSENGERS = 20
_MODE_ALIASES = {
    "bus": "bus",
    "train": "train",
    "flight": "flight",
    "air": "flight",
    "plane": "flight",
}


def create_conversation() -> dict:
    return {
        "step": "source",
        "source": "",
        "destination": "",
        "travel_date": "",
        "passengers": 0,
        "mode": "",
        "selected_option": None,
        "booking": None,
    }


def current_prompt(conversation: dict) -> str:
    prompts = {
        "source": "What city are you travelling from?",
        "destination": "What is your destination?",
        "date": "What date would you like to travel? Use YYYY-MM-DD.",
        "passengers": f"How many passengers? Enter a number from 1 to {_MAX_PASSENGERS}.",
        "mode": "Which mode would you like: bus, train, or flight?",
        "choose_option": "Choose a fare by its number or provider name.",
        "confirm": "Would you like to confirm this booking? Reply yes or no.",
        "complete": "Your booking is confirmed.",
        "cancelled": "This booking was cancelled. Start a new booking to try again.",
    }
    return prompts[conversation["step"]]


def process_message(
    conversation: dict,
    message: str,
    options: list[dict[str, int | str]],
    booking_factory: Callable[[dict, dict[str, int | str]], dict],
) -> str:
    answer = message.strip()
    step = conversation["step"]

    if step == "source":
        if not answer:
            return "Please enter your departure city."
        conversation["source"] = answer
        conversation["step"] = "destination"
        return current_prompt(conversation)

    if step == "destination":
        if not answer:
            return "Please enter your destination city."
        if answer.casefold() == conversation["source"].casefold():
            return "Source and destination must be different. Please enter another city."
        conversation["destination"] = answer
        conversation["step"] = "date"
        return current_prompt(conversation)

    if step == "date":
        try:
            selected_date = date.fromisoformat(answer)
        except ValueError:
            return "Please enter a valid date in YYYY-MM-DD format."
        if selected_date < date.today():
            return "That date has already passed. Please choose today or a future date."
        conversation["travel_date"] = selected_date.isoformat()
        conversation["step"] = "passengers"
        return current_prompt(conversation)

    if step == "passengers":
        if not answer.isdecimal():
            return f"Please enter a whole number from 1 to {_MAX_PASSENGERS}."
        passengers = int(answer)
        if not 1 <= passengers <= _MAX_PASSENGERS:
            return f"Passenger count must be between 1 and {_MAX_PASSENGERS}."
        conversation["passengers"] = passengers
        conversation["step"] = "mode"
        return current_prompt(conversation)

    if step == "mode":
        mode = _MODE_ALIASES.get(answer.casefold())
        if not mode:
            return "Please choose bus, train, or flight."
        conversation["mode"] = mode
        conversation["step"] = "choose_option"
        return (
            f"Here are the demo {mode} fares for "
            f"{conversation['source']} to {conversation['destination']}. "
            "Choose an option by number or provider name."
        )

    if step == "choose_option":
        selected = None
        number_match = re.fullmatch(r"(?:option\s*)?([1-9]\d*)", answer, re.IGNORECASE)
        if number_match:
            index = int(number_match.group(1)) - 1
            if 0 <= index < len(options):
                selected = options[index]
        else:
            selected = next(
                (
                    option
                    for option in options
                    if str(option["provider"]).casefold() == answer.casefold()
                ),
                None,
            )
        if selected is None:
            return "I couldn't match that fare. Choose its displayed number or provider name."
        conversation["selected_option"] = selected
        conversation["step"] = "confirm"
        return (
            f"You chose {selected['provider']} for "
            f"₹{selected['total_price']:,} total. "
            "Would you like to confirm this booking? Reply yes or no."
        )

    if step == "confirm":
        if answer.casefold() in {"yes", "y", "confirm", "book"}:
            conversation["booking"] = booking_factory(
                conversation, conversation["selected_option"]
            )
            conversation["step"] = "complete"
            booking = conversation["booking"]
            return (
                f"Booking confirmed! Your booking ID is **{booking['booking_id']}**.\n\n"
                f"**Ticket summary:** {booking['source']} → {booking['destination']} "
                f"on {booking['travel_date']} · {booking['mode']} · "
                f"{booking['passengers']} passenger(s) · {booking['provider']} · "
                f"₹{booking['total_price']:,} total."
            )
        if answer.casefold() in {"no", "n", "cancel"}:
            conversation["step"] = "cancelled"
            return "Booking cancelled. No ticket was created."
        return "Please reply yes to confirm or no to cancel."

    if step == "complete":
        return f"Your booking is already confirmed. Booking ID: {conversation['booking']['booking_id']}."
    return "This booking was cancelled. Start a new booking to try again."
