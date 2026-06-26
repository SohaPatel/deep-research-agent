import asyncio
from openai import OpenAI
from config import settings


class OpenAIProvider:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> str:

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

            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.2,
            )

            return resp.choices[0].message.content

        return await asyncio.to_thread(_call)