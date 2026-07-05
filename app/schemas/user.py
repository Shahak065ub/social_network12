# app/schemas/user.py

import re
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=5, max_length=1000)
    password: str = Field(min_length=6)

    @field_validator("full_name")
    def validate_full_name(cls, v):
        if not re.match(r"^[a-zа-я\s]+$", v):
            raise ValueError("Только буквы в нижнем регистре")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    is_verified: bool

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
