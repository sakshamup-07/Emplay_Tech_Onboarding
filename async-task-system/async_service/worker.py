import asyncio


async def worker_loop(pool):
    while True:
        async with pool.acquire() as connection:
            task = await connection.fetchrow(
                """
                SELECT id, title, description
                FROM tasks_task
                WHERE status = 'PENDING'
                ORDER BY created_at
                LIMIT 1
                """
            )

        if task:
            async with pool.acquire() as connection:
                await connection.execute(
                    """
                    UPDATE tasks_task
                    SET status = 'PROCESSING'
                    WHERE id = $1
                    """,
                    task["id"]
                )

            print(f"Processing task: {task['title']}")

            # Simulate task processing
            await asyncio.sleep(3)

            async with pool.acquire() as connection:
                await connection.execute(
                    """
                    UPDATE tasks_task
                    SET status = 'COMPLETED'
                    WHERE id = $1
                    """,
                    task["id"]
                )

            print(f"Task completed: {task['title']}")

        await asyncio.sleep(5)