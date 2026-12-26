from datetime import date, time

from pydantic import ConfigDict, BaseModel, field_validator, model_validator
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

class TransferredLessonUpdate(BaseSchema):
    new_date: date | None = None
    new_time_start: time | None = None
    new_time_end: time | None = None

    @model_validator(mode="after")
    def validate_null_required_fields(self):
        required_fields = ["new_date", "new_time_start", "new_time_end"]
        for str_field in required_fields:
            if str_field in self.model_fields_set:
                value = getattr(self, str_field)
                if value is None:
                    raise ValueError(f"Поле {str_field} нельзя обнулить")

        return self

    @model_validator(mode="after")
    def validate_time(self):
        if self.new_time_start and self.new_time_end:
            if self.new_time_end <= self.new_time_start:
                raise ValueError("Время начала занятия должно быть строго меньше времени конца.")
        
        return self