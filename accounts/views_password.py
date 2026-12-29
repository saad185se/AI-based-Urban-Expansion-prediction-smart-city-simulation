"""AM-04: reset a forgotten password by email."""
import json

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import JsonResponse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.http import require_POST


@require_POST
def ask_reset_view(request):
    """Send the reset link by email."""
    email = json.loads(request.body).get('email', '').strip()
    user = User.objects.filter(email__iexact=email, is_active=True).first()
    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        link = request.build_absolute_uri(f'/?uid={uid}&token={token}#reset')
        send_mail('Reset your password', f'Open this link to set a new password:\n{link}', None, [user.email])
    # Same answer for every email, so nobody can find out who has an account
    return JsonResponse({'message': 'If this email is registered, a reset link is on its way.'})


@require_POST
def confirm_reset_view(request):
    """Check the link and save the new password."""
    data = json.loads(request.body)
    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(data.get('uid', ''))))
    except (User.DoesNotExist, ValueError, OverflowError):
        user = None

    if user is None or not default_token_generator.check_token(user, data.get('token', '')):
        return JsonResponse({'error': 'This link is not valid any more. Ask for a new one.'}, status=400)
    try:
        validate_password(data.get('password', ''), user)
    except ValidationError as e:
        return JsonResponse({'error': ' '.join(e.messages)}, status=400)

    user.set_password(data['password'])
    user.save()
    return JsonResponse({'message': 'Password changed.'})
