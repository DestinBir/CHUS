from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model, login, logout, authenticate
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from .models import *
from .forms import *

import random
import string

User = get_user_model()

def generate_password_code():
    numeric_part = ''.join(random.choices(string.digits, k=4))
    password_code = f"CHUS-{numeric_part}"
    return password_code

# Custom decorator to redirect logged-in users
def login_required_for_anonymous(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            # Redirect to home page if user is already logged in
            return redirect('home')
        else:
            # Call original view function if user is not logged in
            return view_func(request, *args, **kwargs)
    return wrapper

# Sign up view
def signup(request):
    error = ''
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get("password")
        username = request.POST.get("username")
        number = request.POST.get("number")
        try:
            user = User.objects.create_user(username=username, password=password, email=email, number=number)
            login(request, user)
            return redirect('home')
        except:
            error = "An error occurred"
    return render(request, 'user/signup.html', {'error': error})

# Logout view
def logout_user(request):
    logout(request)
    return redirect('login')

# Login view
@login_required_for_anonymous
def login_user(request):
    error = ''
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            error = "The password or username is not correct. "
    return render(request, 'user/login.html', {'error': error})

# Profile view
def profile(request):
    title = 'Profile'
    user = request.user
    context = {'user': user, 'title': title}
    return render(request, 'user/user.html', context)

# Change password view
def change_password(request):
    error = ''
    title = 'Change Password'
    submitted = False
    if request.method == 'POST':
        user = request.user
        password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")
        if confirm_password == new_password:
            if user.check_password(password):
                user.set_password(new_password)
                user.save()
                submitted = True
                return render(request, 'registration/connexion.html', {'error': error, 'title': title, 'submitted':submitted})
            else:
                error = "Ce n'est pas votre mot de passe !"
        else:
            error = 'Utiliser le même mot de passe que le nouveau pour confirmer !'
            
    context = {'error': error, 'title': title, 'submitted':submitted}
    
    return render(request, 'user/user.html', context)

# Forget password view
def forget_password(request):
    title = 'Forget Password'
    submitted = False
    error = ''
    
    if request.method == 'POST':
        email = request.POST.get("email")
        try:
            user = User.objects.get(email=email)
            new_password = generate_password_code()
            user.set_password(new_password)
            user.save()
            
            # Envoyer un email à l'utilisateur
            email_subject = 'Votre nouveau mot de passe'
            email_message = f"Votre nouveau mot de passe est : {new_password}. Veuillez vous connecter avec ce nouveau mot de passe et pensez à le changer après la connexion. Merci!"
            email = EmailMessage(email_subject, email_message, from_email='contact@codegrowthalive.com', to=[email])
            email.send()
            
            submitted = True
            
            error = "Le nouveau mot de passe a été envoyé à votre adresse e-mail."
            return render(request, 'user/login.html', {'error': error, 'submitted': submitted,  'title': title})
        except User.DoesNotExist:
            error = "L'e-mail n'est pas correct."
            
    context = {'error': error, 'title': title}
    
    return render(request, 'user/login.html', context)

# Edit profile view
def edit_profile(request, id):
    error = ''
    title = 'Edit User'
    user = User.objects.get(id=id)
    if request.method == 'POST':
        form = UserForm1(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('all_user')
        else:
            error = "There is some empty fields. "
    else:
        form = UserForm1(instance=user)
    context = {
        'form': form,
        'error': error,
        'title': title
    }
    return render(request, 'restau/create.html', context)

# All user view
def all_user(request):
    title = 'All Employee'
    users = User.objects.filter(restaurant=request.user.restaurant)
    context = {'users': users, 'title': title}
    return render(request, 'user/user.html', context)