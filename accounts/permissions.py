"""AM-05: only administrators can open some addresses."""
from functools import wraps

from django.http import JsonResponse


def admin_only(view):
    @wraps(view)
    def check(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Log in first.'}, status=401)
        if not request.user.is_staff:
            return JsonResponse({'error': 'Only an administrator can do this.'}, status=403)
        return view(request, *args, **kwargs)
    return check
