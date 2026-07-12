# models.py
# Models for the auto email service

from django.db import models
from django.contrib.auth.models import User


class EmailLog(models.Model):
    """Tracks every email sent through the system."""

    STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('pending', 'Pending'),
    ]

    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL
    )
    recipient = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default='pending'
    )
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.subject} → {self.recipient}'


class ScheduledEmail(models.Model):
    """Emails to send at a future time."""

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipient = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    scheduled_time = models.DateTimeField()
    is_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_time']

    def __str__(self):
        return f'Scheduled: {self.subject} at {self.scheduled_time}'


class RecurringEmail(models.Model):
    """Recurring email configurations."""

    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipients = models.TextField(
        help_text='Comma-separated email addresses'
    )
    subject = models.CharField(max_length=255)
    message = models.TextField()
    frequency = models.CharField(max_length=10, choices=FREQUENCY_CHOICES)
    is_active = models.BooleanField(default=True)
    last_sent = models.DateTimeField(null=True, blank=True)
    next_run = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def get_recipient_list(self):
        """Splits recipients by comma and strips whitespace."""
        return [
            email.strip() for email in self.recipients.split(',') if email.strip()
        ]

    def __str__(self):
        return f'Recurring ({self.frequency}): {self.subject}'


class BulkEmailJob(models.Model):
    """Bulk email jobs."""

    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    csv_file = models.FileField(upload_to='bulk_csv/')
    subject = models.CharField(max_length=255)
    message = models.TextField()
    total_recipients = models.IntegerField(default=0)
    sent_count = models.IntegerField(default=0)
    failed_count = models.IntegerField(default=0)
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default='processing'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Bulk: {self.subject} ({self.sent_count}/{self.total_recipients})'
