from django.contrib import admin
from django.urls import path

from django.conf.urls.static import static
from main import settings
from .views import *

urlpatterns = [
    path('login', login_user, name='login'),
    path("logout", logout_user, name="logout"),
    path("signup", signup, name="signup"),
    path('profile', profile, name='profile'),
    path('change_password', change_password, name='change_password'),
    path('forget_password', forget_password, name='forget_password'),
    path('edit_profile/<int:id>', edit_profile, name='edit_profile'),
    path("all_user", all_user, name="all_user"),
] 