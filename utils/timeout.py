import asyncio

from utils.exceptions import AgentTimeoutError


async def run_with_timeout(
    coro,
    timeout_seconds: int
):
    try:
        return await asyncio.wait_for(
            coro,
            timeout=timeout_seconds
        )

    except asyncio.TimeoutError:
        raise AgentTimeoutError(
            f"Timed out after "
            f"{timeout_seconds} seconds"
        )