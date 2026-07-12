"""
Views for the Auto Email Service.
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from .models import EmailLog, ScheduledEmail, BulkEmailJob, RecurringEmail
from .forms import ComposeEmailForm, ScheduleEmailForm, BulkEmailForm, RecurringEmailForm, SignupForm
from .tasks import send_bulk_emails


@login_required
def dashboard(request):
    """Display the main dashboard with email statistics."""
    total_sent = EmailLog.objects.filter(user=request.user, status='sent').count()
    total_failed = EmailLog.objects.filter(user=request.user, status='failed').count()
    total_pending = EmailLog.objects.filter(user=request.user, status='pending').count()
    total_scheduled = ScheduledEmail.objects.filter(user=request.user, is_sent=False).count()
    recent_emails = EmailLog.objects.filter(user=request.user).order_by('-created_at')[:10]
    active_recurring = RecurringEmail.objects.filter(user=request.user, is_active=True).count()

    context = {
        'total_sent': total_sent,
        'total_failed': total_failed,
        'total_pending': total_pending,
        'total_scheduled': total_scheduled,
        'recent_emails': recent_emails,
        'active_recurring': active_recurring,
    }
    return render(request, 'mailsender/dashboard.html', context)


@login_required
def compose_email(request):
    """Compose and send a single email."""
    if request.method == 'POST':
        form = ComposeEmailForm(request.POST)
        if form.is_valid():
            address = form.cleaned_data['address']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            log = EmailLog.objects.create(
                user=request.user,
                recipient=address,
                subject=subject,
                message=message,
                status='pending',
            )

            try:
                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,
                    [address],
                    fail_silently=False,
                )
                log.status = 'sent'
                log.sent_at = timezone.now()
                log.save()
                messages.success(request, f'Email sent successfully to {address}!')
                return redirect('mailsender:compose')
            except Exception as e:
                log.status = 'failed'
                log.error_message = str(e)
                log.save()
                messages.error(request, f'Failed to send email: {str(e)}')
    else:
        form = ComposeEmailForm()

    return render(request, 'mailsender/compose.html', {'form': form})


@login_required
def schedule_email(request):
    """Schedule an email for later delivery."""
    if request.method == 'POST':
        form = ScheduleEmailForm(request.POST)
        if form.is_valid():
            scheduled = form.save(commit=False)
            scheduled.user = request.user
            scheduled.save()
            messages.success(request, 'Email scheduled successfully!')
            return redirect('mailsender:dashboard')
    else:
        form = ScheduleEmailForm()

    return render(request, 'mailsender/schedule_email.html', {'form': form})


@login_required
def bulk_email(request):
    """Upload a CSV and send bulk emails."""
    if request.method == 'POST':
        form = BulkEmailForm(request.POST, request.FILES)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            job.save()
            send_bulk_emails.delay(job.id)
            messages.success(request, 'Bulk email job started! Check the email log for progress.')
            return redirect('mailsender:email_log')
    else:
        form = BulkEmailForm()

    return render(request, 'mailsender/bulk_email.html', {'form': form})


@login_required
def recurring_email(request):
    """Create a recurring email schedule."""
    if request.method == 'POST':
        form = RecurringEmailForm(request.POST)
        if form.is_valid():
            recurring = form.save(commit=False)
            recurring.user = request.user
            recurring.save()
            messages.success(request, 'Recurring email created successfully!')
            return redirect('mailsender:dashboard')
    else:
        form = RecurringEmailForm()

    return render(request, 'mailsender/recurring_email.html', {'form': form})


@login_required
def email_log(request):
    """Display the email log for the current user."""
    emails = EmailLog.objects.all().order_by('-created_at')
    return render(request, 'mailsender/email_log.html', {'emails': emails})


def signup_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('mailsender:dashboard')

    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome aboard!')
            return redirect('mailsender:dashboard')
    else:
        form = SignupForm()

    return render(request, 'mailsender/signup.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('mailsender:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully!')
            return redirect('mailsender:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'mailsender/login.html')
