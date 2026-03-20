from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_session
from backend.crud import create_task, delete_task, list_tasks, update_task_status
from backend.schemas import DeleteResponse, TaskCreate, TaskResponse, TaskUpdateStatus

router = APIRouter()


@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def post_task(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_session),
) -> TaskResponse:
    task = await create_task(
        session,
        title=payload.title,
        description=payload.description,
    )
    return TaskResponse.model_validate(task, from_attributes=True)


@router.get("/tasks", response_model=list[TaskResponse])
async def get_tasks(
    session: AsyncSession = Depends(get_session),
) -> list[TaskResponse]:
    tasks = await list_tasks(session)
    return [TaskResponse.model_validate(t, from_attributes=True) for t in tasks]


@router.put("/tasks/{id}", response_model=TaskResponse)
async def put_task_status(
    id: int,
    payload: TaskUpdateStatus,
    session: AsyncSession = Depends(get_session),
) -> TaskResponse:
    if id < 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    task = await update_task_status(
        session,
        task_id=id,
        status=payload.status,
    )
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    return TaskResponse.model_validate(task, from_attributes=True)


@router.delete("/tasks/{id}", response_model=DeleteResponse)
async def delete_task_route(
    id: int,
    session: AsyncSession = Depends(get_session),
) -> DeleteResponse:
    if id < 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    deleted_id = await delete_task(session, task_id=id)
    if deleted_id is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    return DeleteResponse(deleted_id=deleted_id)

