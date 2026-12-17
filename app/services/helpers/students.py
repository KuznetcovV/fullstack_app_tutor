from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.student import Student
from app.exceptions.student import (
    StudentAlreadyExists,
    StudentNotFound
)

async def get_student_or_404(db: AsyncSession, student_id: int) -> Student:
    student = await db.get(Student, student_id)

    if student is None:
        raise StudentNotFound()

    return student

async def check_student_duplicate(db: AsyncSession,
                                  first_name: str,
                                  last_name: str,
                                  phone: str | None,
                                  exclude_student_id: int | None = None) -> None:
    query = (
        select(Student)
        .where(
            Student.first_name == first_name,
            Student.last_name == last_name,
        )
    )

    if exclude_student_id is not None:
        query = query.where(Student.id != exclude_student_id)

    if phone is not None:
        query = query.where(Student.phone == phone)

    result = await db.execute(query)

    existing = result.scalars().first()

    if existing:
        raise StudentAlreadyExists()