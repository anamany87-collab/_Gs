from django.core.management.base import BaseCommand
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from django_apscheduler.models import DjangoJobExecution
from posts.tasks import import_news_from_rss
import logging

logger = logging.getLogger(__name__)


def delete_old_job_executions(max_age=604_800):
    DjangoJobExecution.objects.delete_old_job_executions(max_age)


class Command(BaseCommand):
    help = "Starts the scheduler to import news every hour"

    def handle(self, *args, **options):
        scheduler = BackgroundScheduler()
        scheduler.add_jobstore(DjangoJobStore(), "default")

        # Import news every 60 minutes
        scheduler.add_job(
            import_news_from_rss,
            trigger="interval",
            minutes=60,
            id="import_news_every_hour",
            replace_existing=True,
        )

        # Clean old logs once a week
        scheduler.add_job(
            delete_old_job_executions,
            trigger="interval",
            weeks=1,
            id="delete_old_job_executions",
            replace_existing=True,
        )

        scheduler.start()
        self.stdout.write(self.style.SUCCESS("✅ Scheduler started successfully! News will be imported every hour."))

        try:
            import time
            while True:
                time.sleep(2)
        except KeyboardInterrupt:
            scheduler.shutdown()
            self.stdout.write("Scheduler stopped.")