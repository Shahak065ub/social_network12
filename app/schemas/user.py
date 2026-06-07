# app/schemas/user.py

import re
from pydantic import BaseModel, EmailStr, field_validator


class UserRegister(BaseModel):
    """Схема для регистрации"""

    email: EmailStr
    full_name: str
    password: str

    @field_validator("full_name")
    def validate_full_name(cls, v):
        # только буквы латиницы и кириллицы в нижнем регистре
        if not re.match(r"^[a-zа-я\s]+$", v):
            raise ValueError("Имя должно содержать только буквы в нижнем регистре")
        if len(v) < 5:
            raise ValueError("Имя должно быть больше 5 символов")
        if len(v) > 1000:
            raise ValueError("Имя должно быть меньше 1000 символов")
        return v

    @field_validator("password")
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("Пароль должен быть минимум 6 символов")
        return v


class UserLogin(BaseModel):
    """Схема для логина"""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """Схема ответа — что отдаём пользователю"""

    id: str
    email: str
    full_name: str
    is_verified: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Схема ответа с токенами"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
