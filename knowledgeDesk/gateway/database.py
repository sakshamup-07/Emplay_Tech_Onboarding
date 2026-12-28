
import os
from pathlib import Path

import asyncpg
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


async def create_db_pool():

    pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        min_size=1,
        max_size=10
    )

    return pool


async def check_database(pool):

    async with pool.acquire() as connection:

        result = await connection.fetchval("SELECT 1")

        tables = await connection.fetch("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name IN (
                'conversations_conversation',
                'conversations_message',
                'documents_document'
            )
            ORDER BY table_name
        """)

        return {
            "connected": result == 1,
            "tables": [row["table_name"] for row in tables]
        }


async def conversation_belongs_to_user(
    pool,
    conversation_id,
    user_id
):

    async with pool.acquire() as connection:

        result = await connection.fetchval(
            """
            SELECT EXISTS(
                SELECT 1
                FROM conversations_conversation
                WHERE id = $1 AND user_id = $2
            )
            """,
            conversation_id,
            user_id
        )

        return result


async def create_user_message(pool, conversation_id, content):

    async with pool.acquire() as connection:

        async with connection.transaction():

            message = await connection.fetchrow(
                """
                INSERT INTO conversations_message
                    (conversation_id, role, content, created_at)
                VALUES ($1, $2, $3, NOW())
                RETURNING id, conversation_id, role, content, created_at
                """,
                conversation_id,
                "user",
                content
            )

            await connection.execute(
                """
                UPDATE conversations_conversation
                SET updated_at = NOW()
                WHERE id = $1
                """,
                conversation_id
            )

        return dict(message)


async def create_assistant_message(pool, conversation_id, content):

    async with pool.acquire() as connection:

        async with connection.transaction():

            message = await connection.fetchrow(
                """
                INSERT INTO conversations_message
                    (conversation_id, role, content, created_at)
                VALUES ($1, $2, $3, NOW())
                RETURNING id, conversation_id, role, content, created_at
                """,
                conversation_id,
                "assistant",
                content
            )

            await connection.execute(
                """
                UPDATE conversations_conversation
                SET updated_at = NOW()
                WHERE id = $1
                """,
                conversation_id
            )

        return dict(message)


async def get_conversation_messages(pool, conversation_id):

    async with pool.acquire() as connection:

        messages = await connection.fetch(
            """
            SELECT id, role, content, created_at
            FROM conversations_message
            WHERE conversation_id = $1
            ORDER BY created_at ASC, id ASC
            """,
            conversation_id
        )

        return [dict(message) for message in messages]
