"""AM-06: the administrator sees all users and turns accounts on or off."""
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from .permissions import admin_only


@require_GET
@admin_only
def users_view(request):
    users = [{
        'id': u.id,
        'name': u.first_name or u.username,
        'email': u.email,
        'role': 'Admin' if u.is_staff else 'Standard',
        'active': u.is_active,
        'me': u == request.user,
    } for u in User.objects.order_by('id')]
    return JsonResponse({'users': users})


@require_POST
@admin_only
def toggle_user_view(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if user == request.user:
        return JsonResponse({'error': 'You cannot deactivate your own account.'}, status=400)
    user.is_active = not user.is_active
    user.save()
    state = 'active' if user.is_active else 'inactive'
    return JsonResponse({'message': f'{user.first_name or user.username} is now {state}'})
