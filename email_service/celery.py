import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'email_service.settings')

app = Celery('email_service')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'check-scheduled-emails': {
        'task': 'mailsender.tasks.check_scheduled_emails',
        'schedule': 60.0,
    },
    'check-recurring-emails': {
        'task': 'mailsender.tasks.check_recurring_emails',
        'schedule': 60.0,
    },
}
