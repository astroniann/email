# forms.py
# Forms for the auto email service

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import ScheduledEmail, BulkEmailJob, RecurringEmail


class ComposeEmailForm(forms.Form):
    """Form for composing and sending a single email."""

    address = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'recipient@example.com',
        })
    )
    subject = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Email subject',
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-textarea',
            'placeholder': 'Type your message here...',
            'rows': 5,
        })
    )


class ScheduleEmailForm(forms.ModelForm):
    """Form for scheduling an email to be sent at a future time."""

    class Meta:
        model = ScheduledEmail
        fields = ['recipient', 'subject', 'message', 'scheduled_time']
        widgets = {
            'recipient': forms.EmailInput(attrs={
                'class': 'form-input',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
            }),
            'scheduled_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-input',
            }),
        }


class BulkEmailForm(forms.ModelForm):
    """Form for creating a bulk email job from a CSV file."""

    class Meta:
        model = BulkEmailJob
        fields = ['csv_file', 'subject', 'message']
        widgets = {
            'csv_file': forms.FileInput(attrs={
                'class': 'form-input',
                'accept': '.csv',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
            }),
        }


class RecurringEmailForm(forms.ModelForm):
    """Form for configuring a recurring email."""

    class Meta:
        model = RecurringEmail
        fields = ['recipients', 'subject', 'message', 'frequency', 'next_run']
        widgets = {
            'recipients': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 3,
                'placeholder': 'email1@example.com, email2@example.com',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-input',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-textarea',
            }),
            'frequency': forms.Select(attrs={
                'class': 'form-input',
            }),
            'next_run': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-input',
            }),
        }


class SignupForm(UserCreationForm):
    """User registration form with required email field."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-input'
