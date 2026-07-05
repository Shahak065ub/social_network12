# app/services/post_service.py

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.post import Post
from app.models.like import Like
from app.models.comment import Comment
from app.models.user import User
from app.schemas.post import PostCreate, CommentCreate


async def create_post(data: PostCreate, user: User, db: AsyncSession) -> Post:
    if not user.is_verified:
        raise HTTPException(
            status_code=403, detail="Подтвердите email чтобы создавать посты"
        )
    post = Post(title=data.title, content=data.content, user_id=user.id)
    db.add(post)
    await db.flush()
    return post


async def get_all_posts(db: AsyncSession) -> list[Post]:
    result = await db.execute(select(Post))
    return result.scalars().all()


async def get_post_by_id(post_id: str, db: AsyncSession) -> Post:
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Пост не найден")
    return post


async def delete_post(post_id: str, user: User, db: AsyncSession) -> None:
    post = await get_post_by_id(post_id, db)
    if str(post.user_id) != str(user.id):
        raise HTTPException(status_code=403, detail="Нет прав для удаления этого поста")
    await db.delete(post)


async def create_comment(
    post_id: str, data: CommentCreate, user: User, db: AsyncSession
) -> Comment:
    if not user.is_verified:
        raise HTTPException(
            status_code=403, detail="Подтвердите email чтобы оставлять комментарии"
        )
    await get_post_by_id(post_id, db)
    comment = Comment(content=data.content, user_id=user.id, post_id=post_id)
    db.add(comment)
    await db.flush()
    return comment


async def like_post(post_id: str, user: User, db: AsyncSession) -> dict:
    post = await get_post_by_id(post_id, db)
    if str(post.user_id) == str(user.id):
        raise HTTPException(status_code=400, detail="Нельзя лайкнуть свой пост")
    result = await db.execute(
        select(Like).where(Like.user_id == user.id, Like.post_id == post_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Вы уже лайкнули этот пост")
    db.add(Like(user_id=user.id, post_id=post_id))
    return {"message": "Лайк добавлен"}
