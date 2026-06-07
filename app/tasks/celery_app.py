# app/tasks/celery_app.py

from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "social_network",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.timezone = "Asia/Tashkent"

# Расписание задач
celery_app.conf.beat_schedule = {
    # Каждый день в полночь — удалять неверифицированных юзеров
    "delete-unverified-users-daily": {
        "task": "app.tasks.cleanup.delete_unverified_users",
        "schedule": crontab(hour=0, minute=0),
    },
    # Каждый месяц — удалять все посты
    "delete-old-posts-monthly": {
        "task": "app.tasks.cleanup.delete_old_posts",
        "schedule": crontab(hour=0, minute=0, day_of_month=1),
    },
}
