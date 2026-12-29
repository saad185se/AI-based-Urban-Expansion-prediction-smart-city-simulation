"""AM-08: dashboard."""
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Study


@require_GET
def studies_view(request):
    """Send the saved analyses of the logged-in user only."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Log in first.'}, status=401)
    studies = [{
        'id': s.id,
        'name': s.name,
        'area': s.area,
        'first_year': s.first_year,
        'second_year': s.second_year,
        'boundary': s.boundary,
        'has_image': bool(s.image),
        'updated_at': s.updated_at.isoformat(),
    } for s in Study.objects.filter(owner=request.user)]
    return JsonResponse({'studies': studies})
