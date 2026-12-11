
import asyncio
import aiohttp


async def main():
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(
            "http://127.0.0.1:8001/ws"
        ) as ws:

            async def receive_messages():
                async for message in ws:
                    print("\nReceived:", message.data)

            receiver = asyncio.create_task(receive_messages())

            try:
                while True:
                    message = await asyncio.to_thread(input, "Message: ")
                    await ws.send_str(message)
            finally:
                receiver.cancel()


asyncio.run(main())
