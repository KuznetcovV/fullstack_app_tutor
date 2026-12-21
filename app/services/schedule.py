from datetime import date, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from collections import defaultdict
from app.models.lesson import Lesson, CancelledLesson, TransferredLesson
from app.schemas.schedule import ScheduleResponse, LessonStatus
from app.exceptions.schedule import ScheduleRangeTooLong, ScheduleDateFromAfterDateTo

async def get_schedule_service(
        date_from: date,
        date_to: date | None,
        db: AsyncSession
        ) -> list[ScheduleResponse]:

    schedule = list()

    if date_to is None:
        date_to = date_from

    if date_to < date_from:
        raise ScheduleDateFromAfterDateTo()

    if (date_to - date_from).days + 1 > 31:
        raise ScheduleRangeTooLong()

    query = select(Lesson).order_by(Lesson.time_start, Lesson.id)
    result = await db.execute(query)
    all_lessons = result.scalars().all()

    query_cancelled_lessons = select(CancelledLesson).where(CancelledLesson.lesson_date.between(date_from, date_to))
    result_cancelled_lessons = await db.execute(query_cancelled_lessons)
    cancelled_pairs = {(item.lesson_id, item.lesson_date) for item in result_cancelled_lessons.scalars().all()}

    query_transferred_from_lessons = select(TransferredLesson).where((TransferredLesson.old_date.between(date_from, date_to)))
    result_transfeered_from_lessons = await db.execute(query_transferred_from_lessons)
    transferred_from_pairs = {(item.lesson_id, item.old_date): item for item in result_transfeered_from_lessons.scalars().all()}

    query_transferred_to_lessons = select(TransferredLesson).where((TransferredLesson.new_date.between(date_from, date_to)))
    result_transfeered_to_lessons = await db.execute(query_transferred_to_lessons)
    transfers_by_date = defaultdict(list)

    for transfer in result_transfeered_to_lessons.scalars().all():
        transfers_by_date[transfer.new_date].append(transfer)

    lessons_by_weekday = defaultdict(list)

    for lesson in all_lessons:
        lessons_by_weekday[lesson.day].append(lesson)

    lessons_by_id = {
        lesson.id: lesson for lesson in all_lessons
    }

    current_date = date_from

    while current_date <= date_to:

        for lesson in lessons_by_weekday[current_date.weekday()]:
            if (lesson.id, current_date) in cancelled_pairs:
                schedule.append(ScheduleResponse(
                    lesson_id=lesson.id,
                    student_id=lesson.student_id,
                    time_start=lesson.time_start,
                    time_end=lesson.time_end,
                    lesson_date=current_date,
                    status=LessonStatus.CANCELLED,
                    old_date=None,
                    new_date=None,
                    transfer_id=None
                ))
            elif (lesson.id, current_date) in transferred_from_pairs:
                schedule.append(ScheduleResponse(
                    lesson_id=lesson.id,
                    student_id=lesson.student_id,
                    time_start=lesson.time_start,
                    time_end=lesson.time_end,
                    lesson_date=current_date,
                    status=LessonStatus.TRANSFERRED_FROM,
                    old_date=current_date,
                    new_date=transferred_from_pairs[(lesson.id, current_date)].new_date,
                    transfer_id=transferred_from_pairs[(lesson.id, current_date)].id
                ))
            else:
                schedule.append(ScheduleResponse(
                    lesson_id=lesson.id,
                    student_id=lesson.student_id,
                    time_start=lesson.time_start,
                    time_end=lesson.time_end,
                    lesson_date=current_date,
                    status=LessonStatus.SCHEDULED,
                    old_date=None,
                    new_date=None,
                    transfer_id=None
                ))

        for transfer in transfers_by_date[current_date]:

            lesson = lessons_by_id[transfer.lesson_id]

            schedule.append(ScheduleResponse(
                lesson_id=lesson.id,
                student_id=lesson.student_id,
                time_start=transfer.new_time_start,
                time_end=transfer.new_time_end,
                lesson_date=current_date,
                status=LessonStatus.TRANSFERRED_TO,
                old_date=transfer.old_date,
                new_date=transfer.new_date,
                transfer_id=transfer.id
            ))

        current_date += timedelta(days=1)

    schedule.sort(key=lambda item: (
                  item.lesson_date,
                  item.time_start,
                  item.lesson_id
    ))

    return schedule
