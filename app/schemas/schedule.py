from pydantic import BaseModel
from datetime import time, date
from enum import StrEnum

class LessonStatus(StrEnum):
    SCHEDULED = "scheduled"
    CANCELLED = "cancelled"
    TRANSFERRED_FROM = "transferred_from"
    TRANSFERRED_TO = "transferred_to"

class ScheduleResponse(BaseModel):
    lesson_id: int
    student_id: int
    time_start: time
    time_end: time
    lesson_date: date
    status: LessonStatus
    old_date: date | None = None
    new_date: date | None = None
    transfer_id: int | None = None

class FreeSlotResponse(BaseModel):
    actual_date: date
    time_start: time
    time_end: time