from datetime import date, time

from pydantic import ConfigDict, BaseModel, model_validator
from app.schemas.base_schemas import BaseSchema

class TransferredLessonCreate(BaseSchema):
    lesson_id: int
    old_date: date
    new_date: date
    new_time_start: time
    new_time_end: time

    @model_validator(mode="after")
    def validate_time(self):
        if self.new_time_start >= self.new_time_end:
            raise ValueError("Время начала занятия должно быть строго меньше времени конца.")

        return self

class TransferredLessonResponse(BaseModel):
    id: int
    lesson_id: int
    old_date: date
    new_date: date
    new_time_start: time
    new_time_end: time

    model_config = ConfigDict(
        from_attributes=True
    )