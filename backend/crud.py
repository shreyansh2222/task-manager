import logging

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from backend.models import Task, TaskStatus

logger = logging.getLogger("task-manager")


async def create_task(
    session: AsyncSession,
    *,
    title: str,
    description: str | None,
) -> Task:
    task = Task(title=title, description=description, status=TaskStatus.pending)
    try:
        async with session.begin():
            session.add(task)
            await session.flush()  # ensures task.id is populated
        await session.refresh(task)
        return task
    except SQLAlchemyError:
        logger.exception("Failed to create task")
        raise


async def list_tasks(session: AsyncSession) -> list[Task]:
    result = await session.execute(select(Task).order_by(Task.created_at.desc()))
    return list(result.scalars().all())


async def update_task_status(
    session: AsyncSession,
    *,
    task_id: int,
    status: TaskStatus,
) -> Task | None:
    """
    Returns the updated task, or None if it doesn't exist.
    """
    try:
        async with session.begin():
            result = await session.execute(
                update(Task)
                .where(Task.id == task_id)
                .values(status=status)
            )

            if result.rowcount is None or result.rowcount == 0:
                return None

            task_res = await session.execute(select(Task).where(Task.id == task_id))
            return task_res.scalar_one()
    except SQLAlchemyError:
        logger.exception("Failed to update task status")
        raise


async def delete_task(session: AsyncSession, *, task_id: int) -> int | None:
    """
    Returns deleted id, or None if it doesn't exist.
    """
    try:
        async with session.begin():
            result = await session.execute(delete(Task).where(Task.id == task_id))
            if result.rowcount is None or result.rowcount == 0:
                return None
            return task_id
    except SQLAlchemyError:
        logger.exception("Failed to delete task")
        raise

