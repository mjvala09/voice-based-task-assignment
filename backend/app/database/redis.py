import json
import os
from typing import List, Optional

import redis.asyncio as aioredis

from app.schemas.task import Task

_redis_client: Optional[aioredis.Redis] = None


def get_redis_client() -> aioredis.Redis:
    """Return a shared async Redis client configured from environment variables."""
    global _redis_client
    if _redis_client is None:
        host = os.getenv("REDIS_HOST", "localhost")
        port = int(os.getenv("REDIS_PORT", "6379"))
        db = int(os.getenv("REDIS_DB", "0"))
        password = os.getenv("REDIS_PASSWORD") or None

        _redis_client = aioredis.Redis(
            host=host,
            port=port,
            db=db,
            password=password,
            decode_responses=True,
        )
    return _redis_client


async def close_redis_client() -> None:
    """Close the shared Redis client on application shutdown."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


async def save_task(task: Task) -> None:
    """Persist a task JSON string under task:{id} and add its ID to the tasks set."""
    client = get_redis_client()
    await client.set(f"task:{task.id}", task.model_dump_json())
    await client.sadd("tasks", task.id)


async def get_task(task_id: str) -> Optional[Task]:
    """Retrieve a single task by ID from Redis, or None if not found."""
    client = get_redis_client()
    raw = await client.get(f"task:{task_id}")
    if raw is None:
        return None
    return Task.model_validate(json.loads(raw))


async def get_all_tasks() -> List[Task]:
    """Retrieve all tasks stored in Redis."""
    client = get_redis_client()
    task_ids = await client.smembers("tasks")
    if not task_ids:
        return []

    keys = [f"task:{tid}" for tid in task_ids]
    raw_tasks = await client.mget(keys)
    tasks: List[Task] = []
    for raw in raw_tasks:
        if raw is not None:
            tasks.append(Task.model_validate(json.loads(raw)))
    return tasks
