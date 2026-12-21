from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.transferred_lesson import TransferredLessonCreate
from app.models.lesson import TransferredLesson, CancelledLesson
from app.models.lesson_log import LessonLog
from app.services.schedule import get_schedule_service
from app.services.helpers.lessons import get_lesson_or_404
from app.exceptions.lesson import LessonDateWeekdayMismatch, LessonTimeIntersection, LessonTransferNoChanges, TransferredLessonHasLessonLog, LessonAlreadyTransferred
from sqlalchemy import select
from app.schemas.schedule import LessonStatus

async def create_transferred_lesson_service(db: AsyncSession,
                                            transferred_lesson: TransferredLessonCreate) -> TransferredLesson:
    lesson = await get_lesson_or_404(db=db, lesson_id=transferred_lesson.lesson_id)

    if lesson.day != transferred_lesson.old_date.weekday():
        raise LessonDateWeekdayMismatch()

    if (transferred_lesson.old_date == transferred_lesson.new_date and 
        transferred_lesson.new_time_start == lesson.time_start and
        transferred_lesson.new_time_end == lesson.time_end):
        raise LessonTransferNoChanges()

    lesson_logs_query = select(LessonLog).where(LessonLog.lesson_id == transferred_lesson.lesson_id,
                                                LessonLog.lesson_log_date == transferred_lesson.old_date)
    result = await db.execute(lesson_logs_query)
    existing_log = result.first()
    if existing_log is not None:
        raise TransferredLessonHasLessonLog()

    query = select(TransferredLesson).where(TransferredLesson.lesson_id == transferred_lesson.lesson_id,
                                            TransferredLesson.old_date == transferred_lesson.old_date,
                                            )

    result = await db.execute(query)
    existing_transfer = result.scalar_one_or_none()
    if existing_transfer is not None:
        raise LessonAlreadyTransferred()

    target_date_schedule = await get_schedule_service(db=db, date_from = transferred_lesson.new_date, date_to=None)

    for scheduled_lesson in target_date_schedule:
        if scheduled_lesson.status not in [LessonStatus.CANCELLED, LessonStatus.TRANSFERRED_FROM]:
            if (scheduled_lesson.status == LessonStatus.SCHEDULED and
                scheduled_lesson.lesson_id == transferred_lesson.lesson_id and
                scheduled_lesson.lesson_date == transferred_lesson.old_date               
                ):
                continue

            if transferred_lesson.new_time_start < scheduled_lesson.time_end and transferred_lesson.new_time_end > scheduled_lesson.time_start:
                raise LessonTimeIntersection()

    query = select(CancelledLesson).where(CancelledLesson.lesson_id == transferred_lesson.lesson_id,
                                          CancelledLesson.lesson_date == transferred_lesson.old_date)

    result = await db.execute(query)
    existing_cancel = result.scalar_one_or_none()
    if existing_cancel is not None:
        await db.delete(existing_cancel)

    db_transferred_lesson = TransferredLesson(**transferred_lesson.model_dump())

    db.add(db_transferred_lesson)
    await db.commit()
    await db.refresh(db_transferred_lesson)

    return db_transferred_lesson