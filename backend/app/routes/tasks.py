from typing import List
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status
from openai import OpenAIError
from pydantic import ValidationError
from redis.exceptions import RedisError

from app.database.redis import get_all_tasks, get_task, save_task
from app.schemas.task import Task, VoiceTaskRequest
from app.services.llm_service import extract_task_from_transcript

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/voice", response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task_from_voice(payload: VoiceTaskRequest) -> Task:
    """Extract a task from a voice transcript, validate it, and save it to Redis."""
    transcript = payload.transcript.strip()
    if not transcript:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Transcript cannot be empty.",
        )

    try:
        extracted = await extract_task_from_transcript(transcript)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OpenAI API error: {exc}",
        ) from exc
    except (ValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid task extraction output: {exc}",
        ) from exc

    title = (extracted.title or "").strip()
    assignee_name = (extracted.assignee_name or "").strip()

    if not title or not assignee_name:
        missing = []
        if not title:
            missing.append("title")
        if not assignee_name:
            missing.append("assignee_name")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Could not extract required field(s): {', '.join(missing)}. "
                "Please include both a task title and an assignee name."
            ),
        )

    task = Task(
        id=uuid4().hex[:8],
        title=title,
        assignee_name=assignee_name,
        description=extracted.description.strip() if extracted.description else None,
        priority=extracted.priority,
        due_date=extracted.due_date,
    )

    try:
        await save_task(task)
    except RedisError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to save task to Redis: {exc}",
        ) from exc

    return task


@router.get("", response_model=List[Task])
async def list_tasks() -> List[Task]:
    """Retrieve all saved tasks from Redis."""
    try:
        return await get_all_tasks()
    except RedisError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to fetch tasks from Redis: {exc}",
        ) from exc


@router.get("/{task_id}", response_model=Task)
async def retrieve_task(task_id: str) -> Task:
    """Retrieve a single task by its ID."""
    try:
        task = await get_task(task_id)
    except RedisError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to fetch task from Redis: {exc}",
        ) from exc

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{task_id}' not found.",
        )
    return task
