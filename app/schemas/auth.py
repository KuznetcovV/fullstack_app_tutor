from pydantic import BaseModel, EmailStr, Field, field_validator
from app.schemas.base_schemas import BaseSchema

class LoginRequest(BaseSchema):
    login: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RegisterRequest(BaseSchema):
    login: str = Field(min_length=3, max_length=50)
    email: EmailStr | None = Field(default=None, max_length=255)
    password: str = Field(min_length=8)

class RefreshRequest(BaseSchema):
    refresh_token: str

class LogoutResponse(BaseModel):
    message: str