def ai_chat(user_text: str):
    """
    Lightweight AI intent engine.
    Converts natural language into structured intent.
    Always returns a valid dictionary.
    """

    if not user_text:
        return {
            "intent": "say",
            "text": "I didn’t catch that. Please repeat."
        }

    text = user_text.lower().strip()

    # --- OPEN ANY APP / FILE / FOLDER ---
    if text.startswith("open "):
        return {
            "intent": "open",
            "target": text.replace("open", "", 1).strip()
        }

    # --- SEARCH / GOOGLE ---
    if text.startswith("search ") or text.startswith("google "):
        query = (
            text.replace("search", "", 1)
            .replace("google", "", 1)
            .strip()
        )
        return {
            "intent": "search",
            "query": query
        }

    # --- DEFINITIONS / QUESTIONS ---
    if text.startswith(("what is", "who is", "define", "explain")):
        return {
            "intent": "say",
            "text": generate_definition(text)
        }

    # --- DEFAULT FALLBACK ---
    return {
        "intent": "say",
        "text": "I’m not sure how to do that yet. You can try rephrasing."
    }


def generate_definition(text: str) -> str:
    if "recursion" in text:
        return (
            "Recursion is a programming technique where a function calls itself "
            "to solve a problem by breaking it into smaller parts until a base "
            "condition is reached."
        )

    if "artificial intelligence" in text or text == "ai":
        return (
            "Artificial intelligence is the field of creating machines that can "
            "learn, reason, and perform tasks that normally require human intelligence."
        )

    if "python" in text:
        return (
            "Python is a high-level programming language known for its simplicity "
            "and wide use in automation, web development, and artificial intelligence."
        )

    return "That’s an interesting topic. Can you be more specific?"
