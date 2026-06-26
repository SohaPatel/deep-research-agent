import asyncio
import httpx
from groq import Groq
from config import settings


class GroqProvider:
    def __init__(self):
        self.model = settings.GROQ_MODEL

        # ✅ FORCE SSL bypass ONLY for Groq (fix for self-signed cert issue)
        self.http_client = httpx.Client(
            verify=False,
            timeout=60.0
        )

        self.client = Groq(
            api_key=settings.GROQ_API_KEY,
            http_client=self.http_client
        )

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:

        def _call():
            messages = []

            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            messages.append({
                "role": "user",
                "content": prompt
            })

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.2,
            )

            return response.choices[0].message.content

        return await asyncio.to_thread(_call)