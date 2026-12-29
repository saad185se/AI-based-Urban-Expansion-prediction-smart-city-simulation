"""AM-01 (sign up) and AM-02 (log in)."""
import json

from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.views.decorators.http import require_POST


def user_data(user):
    return {
        'name': user.first_name or user.username,
        'email': user.email,
        'role': 'Admin' if user.is_staff else 'Standard',
    }


@require_POST
def signup_view(request):
    """AM-01: check the form and save the new user."""
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not name:
        return JsonResponse({'error': 'Enter your name.'}, status=400)
    if User.objects.filter(email__iexact=email).exists():
        return JsonResponse({'error': 'An account with this email already exists.'}, status=400)
    try:
        validate_email(email)
        validate_password(password)
    except ValidationError as e:
        return JsonResponse({'error': ' '.join(e.messages)}, status=400)

    user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
    return JsonResponse(user_data(user), status=201)


@require_POST
def login_view(request):
    """AM-02: check the password and start a session."""
    data = json.loads(request.body)
    user = User.objects.filter(email__iexact=data.get('email', '').strip()).first()

    if user is None or not user.check_password(data.get('password', '')):
        return JsonResponse({'error': 'The email or password is incorrect.'}, status=400)
    if not user.is_active:
        return JsonResponse({'error': 'This account is deactivated. Contact the administrator.'}, status=400)
    login(request, user)
    return JsonResponse(user_data(user))