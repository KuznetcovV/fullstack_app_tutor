from fastapi import APIRouter, Depends, status
from app.dependencies.auth import get_current_teacher_or_admin
from app.dependencies.database import get_db
from app.schemas.transferred_lesson import TransferredLessonCreate, TransferredLessonResponse, TransferredLessonUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.transferred_lesson import create_transferred_lesson_service, update_transferred_lesson_service


router = APIRouter(prefix="/transferred-lessons", tags=["Записи о переносах занятий"], dependencies=[Depends(get_current_teacher_or_admin)])

@router.post("/",
             response_model=TransferredLessonResponse,
             status_code=status.HTTP_201_CREATED,
             summary="Создание переноса занятия")
async def create_transferred_lesson(transferred_lesson: TransferredLessonCreate,
                                  db: AsyncSession = Depends(get_db)) -> TransferredLessonResponse:
    
    return await create_transferred_lesson_service(db=db, transferred_lesson=transferred_lesson)

@router.patch("/{transfer_id}",
             response_model=TransferredLessonResponse,
             status_code=status.HTTP_200_OK,
             summary="Обновление переноса занятия")
async def update_transferred_lesson(transfer_id: int, transferred_lesson: TransferredLessonUpdate,
                                    db: AsyncSession = Depends(get_db)) -> TransferredLessonResponse:

    return await update_transferred_lesson_service(db=db, transferred_lesson=transferred_lesson, transfer_id=transfer_id)