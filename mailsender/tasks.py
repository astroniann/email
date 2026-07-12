"""
Celery tasks for the Auto Email Service.
"""

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
import csv
import io


@shared_task
def send_single_email(recipient, subject, message, log_id=None):
    """Send a single email and optionally update the associated EmailLog."""
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [recipient],
            fail_silently=False,
        )
        if log_id:
            from .models import EmailLog
            email_log = EmailLog.objects.get(id=log_id)
            email_log.status = 'sent'
            email_log.sent_at = timezone.now()
            email_log.save()
        return f'Email sent successfully to {recipient}'
    except Exception as e:
        if log_id:
            from .models import EmailLog
            email_log = EmailLog.objects.get(id=log_id)
            email_log.status = 'failed'
            email_log.error_message = str(e)
            email_log.save()
        return f'Failed to send email to {recipient}: {str(e)}'


@shared_task
def send_welcome_email(user_id):
    """Send a welcome email to a newly registered user."""
    from django.contrib.auth.models import User
    from .models import EmailLog

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return

    subject = 'Welcome to Auto Email Service!'
    message = (
        f'Hi {user.username},\n\n'
        f'Welcome aboard! Your account has been created successfully.\n\n'
        f'You can now use the Auto Email Service to send, schedule, and automate your emails.\n\n'
        f'Best regards,\n'
        f'Auto Email Service'
    )

    log = EmailLog.objects.create(
        user=user,
        recipient=user.email,
        subject=subject,
        message=message,
        status='pending',
    )

    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [user.email],
            fail_silently=False,
        )
        log.status = 'sent'
        log.sent_at = timezone.now()
        log.save()
    except Exception:
        log.status = 'failed'
        log.save()


@shared_task
def send_bulk_emails(job_id):
    """Process a bulk email job by reading the attached CSV and sending to each recipient."""
    from .models import BulkEmailJob, EmailLog

    job = BulkEmailJob.objects.get(id=job_id)
    job.status = 'processing'
    job.save()

    csv_file = job.csv_file
    csv_file.open(mode='rb')
    content = csv_file.read().decode('utf-8')
    csv_file.close()

    reader = csv.reader(io.StringIO(content))
    header = next(reader, None)  # Skip header row

    recipients = []
    for row in reader:
        if row:
            recipients.append(row[0].strip())

    job.total_recipients = len(recipients)
    job.save()

    for recipient_email in recipients:
        log = EmailLog.objects.create(
            user=job.user,
            recipient=recipient_email,
            subject=job.subject,
            message=job.message,
            status='pending',
        )
        try:
            send_mail(
                job.subject,
                job.message,
                settings.EMAIL_HOST_USER,
                [recipient_email],
                fail_silently=False,
            )
            log.status = 'sent'
            log.sent_at = timezone.now()
            log.save()
            job.sent_count += 1
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            log.save()
            job.failed_count += 1
        job.save()

    if job.failed_count == job.total_recipients:
        job.status = 'failed'
    else:
        job.status = 'completed'
    job.save()


@shared_task
def check_scheduled_emails():
    """Check for scheduled emails that are due and send them."""
    from .models import ScheduledEmail, EmailLog

    pending_emails = ScheduledEmail.objects.filter(
        is_sent=False,
        scheduled_time__lte=timezone.now(),
    )

    for scheduled_email in pending_emails:
        log = EmailLog.objects.create(
            user=scheduled_email.user,
            recipient=scheduled_email.recipient,
            subject=scheduled_email.subject,
            message=scheduled_email.message,
            status='pending',
        )
        try:
            send_mail(
                scheduled_email.subject,
                scheduled_email.message,
                settings.EMAIL_HOST_USER,
                [scheduled_email.recipient],
                fail_silently=False,
            )
            log.status = 'sent'
            log.sent_at = timezone.now()
            log.save()
            scheduled_email.is_sent = True
            scheduled_email.save()
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
            log.save()


@shared_task
def check_recurring_emails():
    """Check for recurring emails that are due and send them."""
    from .models import RecurringEmail, EmailLog
    from datetime import timedelta

    due_emails = RecurringEmail.objects.filter(
        is_active=True,
        next_run__lte=timezone.now(),
    )

    for recurring_email in due_emails:
        recipient_list = [
            r.strip() for r in recurring_email.recipients.split(',') if r.strip()
        ]

        for recipient_email in recipient_list:
            log = EmailLog.objects.create(
                user=recurring_email.user,
                recipient=recipient_email,
                subject=recurring_email.subject,
                message=recurring_email.message,
                status='pending',
            )
            try:
                send_mail(
                    recurring_email.subject,
                    recurring_email.message,
                    settings.EMAIL_HOST_USER,
                    [recipient_email],
                    fail_silently=False,
                )
                log.status = 'sent'
                log.sent_at = timezone.now()
                log.save()
            except Exception as e:
                log.status = 'failed'
                log.error_message = str(e)
                log.save()

        recurring_email.last_sent = timezone.now()

        if recurring_email.frequency == 'daily':
            recurring_email.next_run = timezone.now() + timedelta(days=1)
        elif recurring_email.frequency == 'weekly':
            recurring_email.next_run = timezone.now() + timedelta(days=7)
        elif recurring_email.frequency == 'monthly':
            recurring_email.next_run = timezone.now() + timedelta(days=30)

        recurring_email.save()
