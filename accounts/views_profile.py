"""AM-03 (log out) and AM-07 (profile)."""
import json

from django.contrib.auth import logout
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods, require_POST

from .models import Profile


@require_POST
def logout_view(request):
    """AM-03: end the session on the server."""
    logout(request)
    return JsonResponse({'message': 'Logged out.'})


@require_http_methods(['GET', 'POST'])
def profile_view(request):
    """AM-07: GET sends the profile, POST saves the changes."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Log in first.'}, status=401)

    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = str(data.get('name', '')).strip()
            affiliation = str(data.get('affiliation', '')).strip()
        except (ValueError, AttributeError):
            return JsonResponse({'error': 'The data is not valid.'}, status=400)
        if not name:
            return JsonResponse({'error': 'Enter your name.'}, status=400)
        if len(name) > 150 or len(affiliation) > 100:
            return JsonResponse({'error': 'The name or affiliation is too long.'}, status=400)
        user.first_name = name
        user.save()
        profile.affiliation = affiliation
        profile.save()

    return JsonResponse({
        'name': user.first_name or user.username,
        'email': user.email,
        'affiliation': profile.affiliation,
        'role': 'Admin' if user.is_staff else 'Standard',
    })
