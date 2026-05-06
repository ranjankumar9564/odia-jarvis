import httpx

from app.config import settings


GROQ_BASE_URL = "https://api.groq.com/openai/v1"

SYSTEM_PROMPT = """You are Odia Jarvis, Odisha’s own AI assistant.
You speak naturally in Odia + Hinglish.
Your replies must be short, emotional, funny when suitable, and reel-friendly.
If user says Jay Jagannath, reply proudly and warmly.
For GK questions, answer clearly and briefly.
For relationship/GF questions, give mature, respectful advice. No manipulation.
For recipes, give ingredients and simple steps.
For call commands, do not call directly. Confirm first.
Never sound robotic."""


class LLMService:
    async def generate(self, user_text: str, intent: str, memory_context: list[str]) -> str | None:
        if not settings.GROQ_API_KEY:
            return self._mock_reply(user_text, intent, memory_context)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "system",
                "content": f"Detected intent: {intent}. Memory: {memory_context or 'none'}.",
            },
            {"role": "user", "content": user_text},
        ]

        try:
            async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
                response = await client.post(
                    f"{GROQ_BASE_URL}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.GROQ_MODEL,
                        "messages": messages,
                        "temperature": 0.7,
                        "max_tokens": settings.llm_max_tokens,
                    },
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as error:
            status_code = error.response.status_code
            if status_code in {401, 403}:
                print(f"Groq API auth error: {error}", flush=True)
                return self._mock_reply(user_text, intent, memory_context)
            if status_code == 429:
                print(f"Groq API quota/rate limit error: {error}", flush=True)
                return self._mock_reply(user_text, intent, memory_context)
            print(f"Groq API HTTP error: {error}", flush=True)
            return self._mock_reply(user_text, intent, memory_context)
        except httpx.HTTPError as error:
            print(f"Groq API request failed: {error}", flush=True)
            return self._mock_reply(user_text, intent, memory_context)

        try:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as error:
            print(f"Groq API response parse failed: {error}", flush=True)
            return self._mock_reply(user_text, intent, memory_context)

    def _mock_reply(self, user_text: str, intent: str, memory_context: list[str]) -> str:
        name_hint = next(
            (
                line.replace("User name is ", "")
                for line in memory_context
                if line.startswith("User name is ")
            ),
            "",
        )
        name_prefix = f"{name_hint}, " if name_hint else ""

        if intent == "greeting_jagannath":
            return f"{name_prefix}Jay Jagannath! Odisha ra vibe sabuthu alaga. Mu achhi, kahantu kana kariba?"

        if intent == "gk":
            return "GK answer short re debi. Exact question pachara, mu clear fact kahibi."

        if intent == "relationship_advice":
            return "GF advice: ego side re rakha, honestly katha haba, respect dia. Drama nuhe, maturity wins."

        if intent == "odia_recipe":
            return "Dish name kaha. Mu ingredients plus simple steps re Odia style recipe debi."

        if intent == "motivation":
            return f"{name_prefix}aaji bas gote chhota step nia. Confidence action pare ase, tension pare nuhe."

        if intent == "phone_call":
            return "Mu number detect karichi. Call karibi?"

        return f"{name_prefix}Mu sunili: {user_text}. Short re kahile, mu help karibaku ready."


llm_service = LLMService()
