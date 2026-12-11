
import asyncio
import aiohttp
import time

URL = "http://127.0.0.1:8001/tasks"


async def send_request(session, request_number):
    start = time.perf_counter()

    async with session.get(URL) as response:
        await response.json()

        duration = time.perf_counter() - start

        print(
            f"Request {request_number}: "
            f"Status {response.status}, "
            f"Time {duration:.3f}s"
        )


async def main():
    async with aiohttp.ClientSession() as session:
        start = time.perf_counter()

        await asyncio.gather(
            *(send_request(session, i) for i in range(1, 51))
        )

        total_time = time.perf_counter() - start

        print(f"\n50 requests completed in {total_time:.3f}s")


if __name__ == "__main__":
    asyncio.run(main())
