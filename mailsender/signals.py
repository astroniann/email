"""
Django signals for the Auto Email Service.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

from .tasks import send_welcome_email


@receiver(post_save, sender=User)
def welcome_email_signal(sender, instance, created, **kwargs):
    """Send a welcome email when a new user is created."""
    if created and instance.email:
        send_welcome_email.delay(instance.id)
