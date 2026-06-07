# app/schemas/post.py

import re
from pydantic import BaseModel, field_validator
from datetime import datetime


class PostCreate(BaseModel):
    """Схема для создания поста"""

    title: str
    content: str

    @field_validator("title")
    def validate_title(cls, v):
        if len(v) < 5:
            raise ValueError("Заголовок должен быть больше 5 символов")
        if len(v) > 1000:
            raise ValueError("Заголовок должен быть меньше 1000 символов")
        if not re.match(r"^[a-zA-Zа-яА-Я0-9\s]+$", v):
            raise ValueError("Заголовок должен содержать только буквы и цифры")
        return v

    @field_validator("content")
    def validate_content(cls, v):
        if len(v) > 10000:
            raise ValueError("Контент должен быть меньше 10000 символов")
        return v


class PostResponse(BaseModel):
    """Схема ответа поста"""

    id: str
    title: str
    content: str
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    """Схема для создания комментария"""

    content: str


class CommentResponse(BaseModel):
    """Схема ответа комментария"""

    id: str
    content: str
    user_id: str
    post_id: str
    created_at: datetime

    class Config:
        from_attributes = True
