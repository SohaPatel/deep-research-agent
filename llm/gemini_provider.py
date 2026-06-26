import asyncio

from google import genai
from google.genai import types

from config import settings


_GEMINI_SEMAPHORE = asyncio.Semaphore(1)
_CACHE: dict[str, str] = {}


class GeminiProvider:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model = settings.GEMINI_MODEL
        self.fallback_model = (
            settings.GEMINI_FALLBACK_MODEL
        )

    async def _generate(
            self,
            prompt: str,
            system_prompt: str = "",
            temperature: float = 0.2,
            model: str | None = None,
            ) -> str:
        
        await asyncio.sleep(2)
        
        contents = prompt
        
        config = types.GenerateContentConfig(
            system_instruction=system_prompt if system_prompt else None,
            temperature=temperature,
            
            )
        
        for attempt in range(3):
            
            try:
                response = await asyncio.to_thread(
                    self.client.models.generate_content,
                    model=model or self.model,
                    contents=contents,
                    config=config,
                )
                
                print("\n========== GEMINI RAW OBJECT ==========")
                print(repr(response))
                print("======================================\n")
                
                text = response.text
                
                if text:
                    return text
                
                print("\n⚠️ Gemini returned empty text.")
                
                print(response)
                
                raise RuntimeError("Empty Gemini response")
            
            except Exception as e:
                
                if "503" not in str(e):
                    raise
                
                if attempt == 2:
                    
                    raise
                
                print(
                    f"\n⚠️ Gemini overloaded. "
                    f"Retry {attempt + 1}/3 in 5 seconds..."
                )
                
                await asyncio.sleep(5)
                
        raise RuntimeError("Failed after retries")

    async def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.2,
    ) -> str:

        cache_key = (
            f"{system_prompt}||"
            f"{temperature}||"
            f"{prompt}"
        )

        if cache_key in _CACHE:
            return _CACHE[cache_key]

        async with _GEMINI_SEMAPHORE:

            try:
                response = await self._generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    model=self.model,
                )

            except Exception as e:

                print(
                    f"\n⚠️ Primary model failed "
                    f"({self.model})"
                )
                print(e)

                if (
                    self.fallback_model
                    == self.model
                ):
                    raise

                print(
                    f"\n🔄 Falling back to "
                    f"{self.fallback_model}\n"
                )

                try:
                    response = await self._generate(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        temperature=temperature,
                        model=self.fallback_model,
                    )

                except Exception as e2:
                    raise RuntimeError(
                        "Both Gemini models failed.\n"
                        f"Primary: {self.model}\n"
                        f"Fallback: "
                        f"{self.fallback_model}\n"
                        f"Error: {e2}"
                    )

        _CACHE[cache_key] = response

        return response