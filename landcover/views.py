"""LC-01: send the land-cover classes to the page."""
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import LandCoverClass


@require_GET
def classes_view(request):
    """Only the active classes are sent."""
    classes = LandCoverClass.objects.filter(is_active=True)
    return JsonResponse({'classes': [
        {'name': c.name, 'colour': c.colour, 'description': c.description} for c in classes
    ]})
