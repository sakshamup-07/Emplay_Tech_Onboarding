
import json

from aiohttp import (
    web,
    ClientSession,
    ClientTimeout,
    ClientError
)

from gateway.database import (
    create_db_pool,
    check_database,
    conversation_belongs_to_user,
    create_user_message,
    get_conversation_messages
)


ALLOWED_ORIGINS = {
    "http://localhost:4200",
    "http://127.0.0.1:4200",
}


async def home(request):
    return web.Response(
        text="KnowledgeDesk Gateway is running!"
    )


async def database_health(request):

    result = await check_database(request.app["db_pool"])

    return web.json_response(result)


async def authenticate_user(request):

    cookie = request.headers.get("Cookie")

    if not cookie:
        return None

    try:
        async with ClientSession() as session:

            async with session.get(
                "http://127.0.0.1:8000/api/auth/me/",
                headers={"Cookie": cookie},
                timeout=ClientTimeout(total=5)
            ) as response:

                if response.status != 200:
                    return None

                data = await response.json()

                return data.get("user_id")

    except (ClientError, TimeoutError):
        return None


async def websocket_handler(request):

    origin = request.headers.get("Origin")

    if origin and origin not in ALLOWED_ORIGINS:
        return web.json_response(
            {"error": "Origin not allowed"},
            status=403
        )

    user_id = await authenticate_user(request)

    if not user_id:
        return web.json_response(
            {"error": "Authentication required"},
            status=401
        )

    ws = web.WebSocketResponse()
    await ws.prepare(request)

    async for message in ws:

        if message.type == web.WSMsgType.TEXT:

            try:
                data = json.loads(message.data)

                action = data.get("action")
                conversation_id = data.get("conversation_id")

                if (
                    not isinstance(conversation_id, int)
                    or isinstance(conversation_id, bool)
                    or conversation_id <= 0
                ):
                    await ws.send_json({
                        "error": "Valid conversation_id is required"
                    })
                    continue

                pool = request.app["db_pool"]

                # Step 4: Check conversation ownership.
                belongs_to_user = await conversation_belongs_to_user(
                    pool,
                    conversation_id,
                    user_id
                )

                if not belongs_to_user:
                    await ws.send_json({
                        "error": "Conversation not found or access denied"
                    })
                    continue

                if action == "send_message":

                    content = data.get("content")

                    if not isinstance(content, str) or not content.strip():
                        await ws.send_json({
                            "error": "Message content cannot be empty"
                        })
                        continue

                    saved_message = await create_user_message(
                        pool,
                        conversation_id,
                        content.strip()
                    )

                    saved_message["created_at"] = (
                        saved_message["created_at"].isoformat()
                    )

                    await ws.send_json({
                        "message": "Message saved successfully",
                        "data": saved_message
                    })

                elif action == "get_messages":

                    messages = await get_conversation_messages(
                        pool,
                        conversation_id
                    )

                    for item in messages:
                        item["created_at"] = item["created_at"].isoformat()

                    await ws.send_json({
                        "conversation_id": conversation_id,
                        "messages": messages
                    })

                else:
                    await ws.send_json({
                        "error": "Invalid action"
                    })

            except (json.JSONDecodeError, TypeError):
                await ws.send_json({
                    "error": "Invalid JSON message"
                })

        elif message.type == web.WSMsgType.ERROR:
            print("WebSocket error:", ws.exception())

    return ws


async def startup(app):
    app["db_pool"] = await create_db_pool()
    print("PostgreSQL connection pool created!")


async def cleanup(app):
    await app["db_pool"].close()
    print("PostgreSQL connection pool closed!")


def create_app():

    app = web.Application()

    app.router.add_get("/", home)
    app.router.add_get("/health/db", database_health)
    app.router.add_get("/ws", websocket_handler)

    app.on_startup.append(startup)
    app.on_cleanup.append(cleanup)

    return app


if __name__ == "__main__":
    web.run_app(
        create_app(),
        host="127.0.0.1",
        port=8001
    )
