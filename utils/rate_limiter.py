import asyncio


class RateLimiter:
    def __init__(
        self,
        requests_per_second: int = 2
    ):
        self.interval = 1 / requests_per_second
        self.last_request = 0.0

    async def wait(self):
        now = asyncio.get_event_loop().time()

        elapsed = now - self.last_request

        if elapsed < self.interval:
            await asyncio.sleep(
                self.interval - elapsed
            )

        self.last_request = (
            asyncio.get_event_loop().time()
        )