"""
URL configuration for the Auto Email Service.
"""

from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

app_name = 'mailsender'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('compose/', views.compose_email, name='compose'),
    path('schedule/', views.schedule_email, name='schedule'),
    path('bulk/', views.bulk_email, name='bulk'),
    path('recurring/', views.recurring_email, name='recurring'),
    path('log/', views.email_log, name='email_log'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='/login/'), name='logout'),
]
