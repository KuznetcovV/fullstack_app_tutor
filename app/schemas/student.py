from pydantic import BaseModel, field_validator, ConfigDict, model_validator
from app.schemas.base_schemas import BaseSchema
import phonenumbers

def normalize_phone_number(value: str | None) -> str | None:
    if value is None:
        return value

    try:
        phone_number = phonenumbers.parse(value, "RU")
    except phonenumbers.NumberParseException:
        raise ValueError("Указан некорректный номер")

    check = phonenumbers.is_valid_number(phone_number)
    if check:
        return phonenumbers.format_number(phone_number, phonenumbers.PhoneNumberFormat.E164)
    raise ValueError("Указан некорректный номер")

class StudentCreate(BaseSchema):
    first_name: str
    last_name: str
    number_of_class: int
    phone: str | None = None
    parent_name: str | None = None
    parent_phone: str | None = None
    notes: str | None = None
    is_active: bool = True

    @field_validator("first_name", "parent_name")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return value

        if not value:
            raise ValueError("Имя не может быть пустым")

        if len(value) > 100:
            raise ValueError("Длина имени должна быть не более 100 символов")

        return value
        
    @field_validator("last_name")
    @classmethod
    def validate_last_name(cls, value):

        if not value:
            raise ValueError("Фамилия не может быть пустой")
        
        if len(value) > 100:
            raise ValueError("Длина фамилии должна быть не более 100 символов")

        return value

    @field_validator("number_of_class")
    @classmethod
    def validate_number_of_class(cls, value):
        if not 1 <= value <= 11:
            raise ValueError(
                "Номер класса должен быть от 1 до 11 включительно"
            )
        return value
        
    @field_validator("phone", "parent_phone")
    @classmethod
    def validate_phone(cls, value: str | None):
        return normalize_phone_number(value)

    
    @field_validator("notes")
    @classmethod
    def validate_notes(cls, value: str | None):
        if value is None:
            return value
        
        if len(value) > 1000:
            raise ValueError("Комментарий слишком длинный (больше 1000 символов)")
        
        return value

    

class StudentResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    number_of_class: int
    phone: str | None = None
    parent_name: str | None = None
    parent_phone: str | None = None
    notes: str | None = None
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True
    )

class StudentUpdate(BaseSchema):
    first_name: str | None = None
    last_name: str | None = None
    number_of_class: int | None = None
    phone: str | None = None
    parent_name: str | None = None
    parent_phone: str | None = None
    notes: str | None = None
    is_active: bool | None = None

    @field_validator("first_name", "parent_name")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return value

        if not value:
            raise ValueError("Имя не может быть пустым")

        if len(value) > 100:
            raise ValueError("Длина имени должна быть не более 100 символов")

        return value
        
    @field_validator("last_name")
    @classmethod
    def validate_last_name(cls, value):
        if value is None:
            return value

        if not value:
            raise ValueError("Фамилия не может быть пустой")
        
        if len(value) > 100:
            raise ValueError("Длина фамилии должна быть не более 100 символов")

        return value

    @field_validator("number_of_class")
    @classmethod
    def validate_number_of_class(cls, value):
        if value is None:
            return value

        if not 1 <= value <= 11:
            raise ValueError(
                "Номер класса должен быть от 1 до 11 включительно"
            )
        return value
        
    @field_validator("phone", "parent_phone")
    @classmethod
    def validate_phone(cls, value: str | None):
        return normalize_phone_number(value)
    
    @field_validator("notes")
    @classmethod
    def validate_notes(cls, value: str | None):
        if value is None:
            return value
        
        if len(value) > 1000:
            raise ValueError("Комментарий слишком длинный (больше 1000 символов)")
        
        return value

    @model_validator(mode="after")
    def validate_null_required_fields(self):
        required_fields = ["first_name", "last_name", "number_of_class", "is_active"]
        for str_field in required_fields:
            if str_field in self.model_fields_set:
                value = getattr(self, str_field)
                if value is None:
                    raise ValueError(f"Поле {str_field} нельзя обнулить")

        return self