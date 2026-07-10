from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "brflor_hub",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.beat_schedule = {
    "collect-pncp-every-6-hours": {
        "task": "app.workers.tasks.collect_pncp",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    "analyze-pending-opportunities-every-hour": {
        "task": "app.workers.tasks.analyze_pending_opportunities",
        "schedule": crontab(minute=30, hour="*"),
    },
}
celery_app.conf.timezone = "America/Sao_Paulo"
