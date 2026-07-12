# admin.py
# Admin configuration for the auto email service

from django.contrib import admin
from .models import EmailLog, ScheduledEmail, RecurringEmail, BulkEmailJob


@admin.register(EmailLog)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'subject', 'status', 'created_at', 'sent_at']
    list_filter = ['status', 'created_at']
    search_fields = ['recipient', 'subject']


@admin.register(ScheduledEmail)
class ScheduledEmailAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'subject', 'scheduled_time', 'is_sent']
    list_filter = ['is_sent']


@admin.register(RecurringEmail)
class RecurringEmailAdmin(admin.ModelAdmin):
    list_display = ['subject', 'frequency', 'is_active', 'last_sent', 'next_run']
    list_filter = ['frequency', 'is_active']


@admin.register(BulkEmailJob)
class BulkEmailJobAdmin(admin.ModelAdmin):
    list_display = ['subject', 'total_recipients', 'sent_count', 'failed_count', 'status', 'created_at']
    list_filter = ['status']
