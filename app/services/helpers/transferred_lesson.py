from sqlalchemy.ext.asyncio import AsyncSession
from app.models.lesson import TransferredLesson
from app.exceptions.lesson import TransferredLessonNotFound

async def get_transferred_lesson_or_404(db: AsyncSession, transferred_lesson_id: int) -> TransferredLesson:
    transferred_lesson = await db.get(TransferredLesson, transferred_lesson_id)

    if transferred_lesson is None:
        raise TransferredLessonNotFound()

    return transferred_lesson