# app/routers/posts.py

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.schemas.post import PostCreate, PostResponse, CommentCreate, CommentResponse
from app.services.post_service import (
    create_post,
    get_all_posts,
    get_post_by_id,
    delete_post,
    create_comment,
    like_post,
)
from app.utils.jwt import decode_token
from fastapi import HTTPException

router = APIRouter(prefix="/posts", tags=["posts"])


async def get_current_user(token: str, db: AsyncSession) -> User:
    try:
        user_id = decode_token(token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Недействительный токен")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@router.post("/", response_model=PostResponse, status_code=201)
async def create_post_route(
    data: PostCreate, token: str, db: AsyncSession = Depends(get_db)
):
    user = await get_current_user(token, db)
    return await create_post(data, user, db)


@router.get("/", response_model=list[PostResponse])
async def get_posts_route(db: AsyncSession = Depends(get_db)):
    return await get_all_posts(db)


@router.get("/{post_id}", response_model=PostResponse)
async def get_post_route(post_id: str, db: AsyncSession = Depends(get_db)):
    return await get_post_by_id(post_id, db)


@router.delete("/{post_id}", status_code=204)
async def delete_post_route(
    post_id: str, token: str, db: AsyncSession = Depends(get_db)
):
    user = await get_current_user(token, db)
    await delete_post(post_id, user, db)


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=201)
async def create_comment_route(
    post_id: str, data: CommentCreate, token: str, db: AsyncSession = Depends(get_db)
):
    user = await get_current_user(token, db)
    return await create_comment(post_id, data, user, db)


@router.post("/{post_id}/like", status_code=200)
async def like_post_route(post_id: str, token: str, db: AsyncSession = Depends(get_db)):
    user = await get_current_user(token, db)
    return await like_post(post_id, user, db)
