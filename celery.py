import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_Gs.settings')  # ← Change to your project name

app = Celery('project_social')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()