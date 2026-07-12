# apps.py
# App configuration for the mailsender app

from django.apps import AppConfig


class MailsenderConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mailsender'

    def ready(self):
        import mailsender.signals  # noqa: F401
