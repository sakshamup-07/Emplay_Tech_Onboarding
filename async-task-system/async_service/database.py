
import os
import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def create_db_pool():
    pool = await asyncpg.create_pool(
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432))
    )

    return pool


async def get_all_tasks(pool):
    async with pool.acquire() as connection:
        tasks = await connection.fetch(
            "SELECT id, title, status FROM tasks_task"
        )

        return tasks


async def create_task(pool, title, description):
    async with pool.acquire() as connection:
        task = await connection.fetchrow(
            """
            INSERT INTO tasks_task
                (title, description, status, created_at, updated_at)
            VALUES ($1, $2, $3, NOW(), NOW())
            RETURNING id, title, status
            """,
            title,
            description,
            "PENDING"
        )

        return dict(task)


async def cancel_task(pool, task_id):
    async with pool.acquire() as connection:
        task = await connection.fetchrow(
            "SELECT id, status FROM tasks_task WHERE id = $1",
            task_id
        )

        if task is None:
            return "NOT_FOUND"

        if task["status"] != "PENDING":
            return "INVALID_STATUS"

        await connection.execute(
            """
            UPDATE tasks_task
            SET status = 'CANCELLED'
            WHERE id = $1
            """,
            task_id
        )

        return "CANCELLED"
