import re


PHONE_PATTERN = re.compile(r"(?:call|phone|dial)\s*(?:number)?\s*(\+?\d[\d\s-]{7,}\d)", re.IGNORECASE)


class IntentRouter:
    def detect(self, text: str) -> tuple[str, dict | None]:
        normalized = text.lower().strip()
        phone_match = PHONE_PATTERN.search(text)

        if phone_match:
            phone_number = re.sub(r"[^\d+]", "", phone_match.group(1))
            return "phone_call", {"type": "CALL", "phoneNumber": phone_number}

        if any(term in normalized for term in ["jay jagannath", "jai jagannath", "jagannath"]):
            return "greeting_jagannath", None

        if any(term in normalized for term in ["gk", "general knowledge", "capital", "who is", "what is", "when did"]):
            return "gk", None

        if any(term in normalized for term in ["girlfriend", "gf", "relationship", "love", "crush", "breakup", "date"]):
            return "relationship_advice", None

        if any(term in normalized for term in ["recipe", "odia food", "pakhala", "dalma", "chenna poda", "cooking"]):
            return "odia_recipe", None

        if any(term in normalized for term in ["motivate", "motivation", "sad", "tired", "confidence", "fail"]):
            return "motivation", None

        return "general_chat", None


intent_router = IntentRouter()
