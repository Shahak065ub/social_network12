# app/tasks/cleanup.py

from datetime import datetime, timedelta

from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.models.user import User
from app.tasks.celery_app import celery_app

sync_engine = create_engine(
    settings.DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")
)
SyncSession = sessionmaker(bind=sync_engine)


@celery_app.task
def delete_unverified_users():
    """Удаляет пользователей которые не верифицировались за 30 дней"""
    with SyncSession() as session:
        deadline = datetime.utcnow() - timedelta(days=30)
        session.execute(
            delete(User).where(
                User.is_verified.is_(False),
                User.created_at < deadline,
            )
        )
        session.commit()
        print("Неверифицированные пользователи удалены")


@celery_app.task
def delete_old_posts():
    """Удаляет все посты старше 30 дней"""
    with SyncSession() as session:
        deadline = datetime.utcnow() - timedelta(days=30)
