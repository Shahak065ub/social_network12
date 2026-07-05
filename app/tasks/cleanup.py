# app/tasks/cleanup.py

import asyncio
from datetime import datetime, timedelta

from sqlalchemy import delete

from app.database import AsyncSessionLocal
from app.models.post import Post
from app.models.user import User
from app.tasks.celery_app import celery_app


async def _delete_unverified_users():
    async with AsyncSessionLocal() as session:
        deadline = datetime.utcnow() - timedelta(days=30)
        await session.execute(
            delete(User).where(
                User.is_verified.is_(False),
                User.created_at < deadline,
            )
        )
        await session.commit()


async def _delete_old_posts():
    async with AsyncSessionLocal() as session:
        deadline = datetime.utcnow() - timedelta(days=30)
        await session.execute(delete(Post).where(Post.created_at < deadline))
        await session.commit()


@celery_app.task
def delete_unverified_users():
    asyncio.get_event_loop().run_until_complete(_delete_unverified_users())


@celery_app.task
def delete_old_posts():
    asyncio.get_event_loop().run_until_complete(_delete_old_posts())
