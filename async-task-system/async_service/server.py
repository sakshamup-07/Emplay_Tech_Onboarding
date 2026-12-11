
import asyncio
from aiohttp import web
from pydantic import ValidationError

from async_service.database import (
    create_db_pool,
    get_all_tasks,
    create_task,
    cancel_task
)
from async_service.schemas import TaskCreate
from async_service.worker import worker_loop

connected_clients = set()


async def home(request):
    return web.Response(text="Async service is running!")


async def websocket_handler(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)

    connected_clients.add(ws)

    try:
        async for message in ws:
            if message.type == web.WSMsgType.TEXT:
                for client in connected_clients:
                    if not client.closed:
                        await client.send_str(message.data)

    finally:
        connected_clients.discard(ws)

    return ws


async def startup(app):
    app["db_pool"] = await create_db_pool()
    print("Database pool created")

    app["worker_task"] = asyncio.create_task(
        worker_loop(app["db_pool"])
    )


async def cleanup(app):
    app["worker_task"].cancel()

    try:
        await app["worker_task"]
    except asyncio.CancelledError:
        print("Worker stopped")

    await app["db_pool"].close()
    print("Database pool closed")


async def tasks_handler(request):
    pool = request.app["db_pool"]
    tasks = await get_all_tasks(pool)

    result = []

    for task in tasks:
        result.append(dict(task))

    return web.json_response(result)


async def create_task_handler(request):
    try:
        data = await request.json()
        task_data = TaskCreate(**data)

    except ValidationError as e:
        return web.json_response(
            {"error": e.errors(include_context=False)},
            status=400
        )

    except ValueError:
        return web.json_response(
            {"error": "Invalid JSON"},
            status=400
        )

    pool = request.app["db_pool"]

    task = await create_task(
        pool,
        task_data.title,
        task_data.description
    )

    return web.json_response(task, status=201)


async def cancel_task_handler(request):
    task_id = int(request.match_info["task_id"])

    result = await cancel_task(
        request.app["db_pool"],
        task_id
    )

    if result == "NOT_FOUND":
        return web.json_response(
            {"error": "Task not found"},
            status=404
        )

    if result == "INVALID_STATUS":
        return web.json_response(
            {"error": "Only pending tasks can be cancelled"},
            status=400
        )

    return web.json_response(
        {"message": "Task cancelled successfully"}
    )


app = web.Application()

app.router.add_get("/", home)
app.router.add_get("/ws", websocket_handler)
app.router.add_get("/tasks", tasks_handler)
app.router.add_post("/tasks", create_task_handler)
app.router.add_delete("/tasks/{task_id}", cancel_task_handler)

app.on_startup.append(startup)
app.on_cleanup.append(cleanup)


if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=8001)
