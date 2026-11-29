from google import genai


def answer_question(question: str, conversation: dict, api_key: str) -> str:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=(
            "You are a concise helper for a ticket-booking demo. Answer the user's "
            "general question briefly. Do not claim to check live availability or "
            "prices; fares in this app are illustrative. Do not confirm, cancel, or "
            "alter a booking. The current booking step is "
            f"{conversation['step']}. User question: {question}"
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")
    return response.text
