# app/routers/posts.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.post import Post
from app.models.user import User
from app.models.comment import Comment
from app.models.like import Like
from app.schemas.post import PostCreate, PostResponse, CommentCreate, CommentResponse
from app.utils.jwt import decode_token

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
async def create_post(data: PostCreate, token: str, db: AsyncSession = Depends(get_db)):
    user = await get_current_user(token, db)
    if not user.is_verified:
        raise HTTPException(
            status_code=403, detail="Подтвердите email чтобы создавать посты"
        )
    post = Post(title=data.title, content=data.content, user_id=user.id)
    db.add(post)
    await db.flush()
    return post


@router.get("/", response_model=list[PostResponse])
async def get_posts(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post))
    return result.scalars().all()


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    return post


@router.delete("/{post_id}", status_code=204)
async def delete_post(post_id: str, token: str, db: AsyncSession = Depends(get_db)):
    user = await get_current_user(token, db)
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    if post.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет прав для удаления этого поста")
    await db.delete(post)


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=201)
async def create_comment(
    post_id: str, data: CommentCreate, token: str, db: AsyncSession = Depends(get_db)
):
    user = await get_current_user(token, db)
    if not user.is_verified:
        raise HTTPException(
            status_code=403, detail="Подтвердите email чтобы оставлять комментарии"
        )
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    comment = Comment(content=data.content, user_id=user.id, post_id=post_id)
    db.add(comment)
    await db.flush()
    return comment


@router.post("/{post_id}/like", status_code=200)
async def like_post(post_id: str, token: str, db: AsyncSession = Depends(get_db)):
    user = await get_current_user(token, db)
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    if post.user_id == user.id:
        raise HTTPException(status_code=400, detail="Нельзя лайкнуть свой пост")
    result = await db.execute(
        select(Like).where(Like.user_id == user.id, Like.post_id == post_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Вы уже лайкнули этот пост")
    db.add(Like(user_id=user.id, post_id=post_id))
    return {"message": "Лайк добавлен"}
