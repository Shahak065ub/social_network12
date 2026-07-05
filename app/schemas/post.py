# app/schemas/post.py

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    title: str = Field(
        min_length=5,
        max_length=1000,
        pattern=r"^[a-zA-Zа-яА-Я0-9\s]+$",
    )
    content: str = Field(max_length=10000)


class PostResponse(BaseModel):
    id: UUID
    title: str
    content: str
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CommentCreate(BaseModel):
    content: str


class CommentResponse(BaseModel):
    id: UUID
    content: str
    user_id: UUID
    post_id: UUID
    created_at: datetime

    model_config = {"from_attributes": True}
