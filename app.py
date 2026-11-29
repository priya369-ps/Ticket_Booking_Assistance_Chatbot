import os

import streamlit as st

from ticket_booking.booking import create_booking
from ticket_booking.catalog import get_fare_options
from ticket_booking.conversation import (
    create_conversation,
    current_prompt,
    process_message,
)
from ticket_booking.gemini_assistant import answer_question


st.set_page_config(
    page_title="Ticket Booking Assistant",
    page_icon="🎟️",
    layout="wide",
)


def get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        return key
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except FileNotFoundError:
        return ""


def start_new_chat() -> None:
    st.session_state.conversation = create_conversation()
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! I can help you book tickets."}
    ]
    st.session_state.last_error = ""


if "conversation" not in st.session_state:
    start_new_chat()

conversation = st.session_state.conversation
api_key = get_api_key()

st.title("🎟️ Ticket Booking Assistant")
st.caption("Compare demo fares and book a bus, train, or flight in a few chat messages.")

with st.sidebar:
    st.subheader("Booking dashboard")
    st.metric("Booking status", conversation["step"].replace("_", " ").title())
    st.metric("Passengers", conversation["passengers"] or "—")
    st.caption(
        "Gemini assistance is enabled."
        if api_key
        else "Add GEMINI_API_KEY to enable Gemini help. Booking works without it."
    )
    if st.button("Start a new booking", use_container_width=True):
        start_new_chat()
        st.rerun()

left, right = st.columns([1.5, 1])
with left:
    st.subheader("Chat")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if conversation["step"] == "choose_option":
        st.markdown("#### Available demo options")
        for index, option in enumerate(
            get_fare_options(
                conversation["mode"],
                conversation["source"],
                conversation["destination"],
                conversation["travel_date"],
                conversation["passengers"],
            ),
            start=1,
        ):
            st.info(
                f"**{index}. {option['provider']}** · "
                f"₹{option['price_per_person']:,} per passenger · "
                f"**₹{option['total_price']:,} total**"
            )
        st.caption("Prices are illustrative demo fares and are not live quotes.")

    if st.session_state.last_error:
        st.error(st.session_state.last_error)

    user_message = st.chat_input("Type your answer")
    if user_message:
        st.session_state.messages.append(
            {"role": "user", "content": user_message}
        )
        st.session_state.last_error = ""

        if user_message.strip().lower() in {"help", "?"} or "?" in user_message:
            if api_key:
                try:
                    response = answer_question(user_message, conversation, api_key)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response}
                    )
                except Exception as error:
                    st.session_state.last_error = (
                        f"Gemini could not answer this question: {error}"
                    )
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": (
                                "I couldn't reach Gemini just now. "
                                f"To continue, {current_prompt(conversation)}"
                            ),
                        }
                    )
            else:
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": (
                            "Gemini help is not configured. You can continue the "
                            f"booking: {current_prompt(conversation)}"
                        ),
                    }
                )
        else:
            options = []
            if conversation["step"] == "choose_option":
                options = get_fare_options(
                    conversation["mode"],
                    conversation["source"],
                    conversation["destination"],
                    conversation["travel_date"],
                    conversation["passengers"],
                )
            reply = process_message(
                conversation,
                user_message,
                options,
                create_booking,
            )
            st.session_state.messages.append(
                {"role": "assistant", "content": reply}
            )
        st.rerun()

with right:
    st.subheader("Your journey")
    if conversation["source"] and conversation["destination"]:
        st.write(f"**Route:** {conversation['source']} → {conversation['destination']}")
    else:
        st.write("**Route:** Not selected")
    st.write(f"**Date:** {conversation['travel_date'] or 'Not selected'}")
    st.write(f"**Mode:** {conversation['mode'] or 'Not selected'}")

    if conversation["booking"]:
        booking = conversation["booking"]
        st.success("Booking confirmed")
        st.code(booking["booking_id"], language=None)
        st.write(f"**Provider:** {booking['provider']}")
        st.write(f"**Passengers:** {booking['passengers']}")
        st.write(f"**Total:** ₹{booking['total_price']:,}")
    elif conversation["step"] == "cancelled":
        st.warning("This booking was cancelled.")
    else:
        st.info("Your ticket summary will appear here after confirmation.")
