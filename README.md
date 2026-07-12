# Auto Email Service


## Overview

A full-featured Django-based automated email service with scheduling, bulk sending, recurring emails, and welcome email automation. Built with Django, Celery, and Gmail SMTP integration.

## Features

| Feature | Description |
|---------|-------------|
| **Compose & Send** | Send emails instantly via a web form |
| **Scheduled Emails** | Schedule emails to be sent at a specific future date/time |
| **Bulk Emailing** | Upload a CSV file of recipients and send to all |
| **Welcome Emails** | Automatically sends a welcome email when a new user signs up |
| **Recurring Emails** | Set up daily, weekly, or monthly automated email sends |
| **Dashboard** | Central hub showing stats, recent activity, quick actions |
| **Email Log** | Track all emails with status (sent/failed/pending) |
| **Auth System** | User signup & login with session management |

## Tech Stack

- **Backend:** Python 3.x, Django 4.x+
- **Task Queue:** Celery 5.x with SQLite broker (no Redis needed)
- **Scheduler:** Django Celery Beat
- **Email:** Gmail SMTP
- **Frontend:** HTML5, CSS3 (dark glassmorphism theme)
- **Database:** SQLite

## Project Structure

```
email/
├── manage.py
├── requirements.txt
├── email_service/
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── mailsender/
    ├── __init__.py
    ├── apps.py
    ├── models.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    ├── tasks.py
    ├── signals.py
    ├── admin.py
    ├── migrations/
    ├── static/
    │   └── mailsender/
    │       └── style.css
    └── templates/
        └── mailsender/
            ├── base.html
            ├── dashboard.html
            ├── compose.html
            ├── schedule_email.html
            ├── bulk_email.html
            ├── recurring_email.html
            ├── email_log.html
            ├── signup.html
            └── login.html
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Gmail SMTP

Open `email_service/settings.py` and update:

```python
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

> **Note:** Generate an App Password from Google Account → Security → 2-Step Verification → App Passwords.

### 3. Run Migrations

```bash
py manage.py migrate
```

### 4. Start the Django Server

```bash
py manage.py runserver
```

### 5. Start the Celery Worker (for scheduled/recurring/bulk emails)

Open a second terminal:

```bash
celery -A email_service worker --pool=solo -l info
```

### 6. Start Celery Beat (for periodic task scheduling)

Open a third terminal:

```bash
celery -A email_service beat -l info
```

### 7. Open in Browser

Navigate to `http://127.0.0.1:8000/` — sign up to create an account and start using the service.

## How It Works

- **Manual emails** are sent immediately when you submit the compose form
- **Scheduled emails** are stored in the database; Celery Beat checks every 60 seconds and sends any that are due
- **Bulk emails** parse the uploaded CSV and send to each recipient asynchronously via Celery
- **Recurring emails** run on a daily/weekly/monthly cycle managed by Celery Beat
- **Welcome emails** are triggered automatically via Django signals when a new user registers

## License

This project is open source and available for personal and educational use.

---
