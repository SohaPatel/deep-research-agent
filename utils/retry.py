import asyncio
import random


async def retry_with_backoff(func, max_retries=3, base_delay=1):

    last_exception = None

    for attempt in range(max_retries):

        try:
            return await func()

        except Exception as e:
            last_exception = e

            wait_time = base_delay * (2 ** attempt) + random.uniform(0, 0.5)

            print(f"[RETRY] attempt {attempt + 1} failed, retrying in {wait_time:.2f}s")

            await asyncio.sleep(wait_time)

    raise last_exception