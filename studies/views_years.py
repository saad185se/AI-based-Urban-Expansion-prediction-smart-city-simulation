"""IP-03: historical years."""
from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import ImageryYear


def check_years(first, second):
    """Return an error message, or None when both years are fine."""
    available = ImageryYear.objects.filter(available=True, year__in=[first, second])
    if first >= second:
        return 'The second year must be later than the first year.'
    if available.count() != 2:
        return 'One of these years has no satellite images.'
    return None


@require_GET
def years_view(request):
    """Send the list of years that the user can select."""
    years = ImageryYear.objects.filter(available=True).values_list('year', flat=True)
    return JsonResponse({'years': list(years)})


@require_GET
def check_years_view(request):
    """Check the two selected years, for example ?first=2015&second=2025."""
    try:
        first, second = int(request.GET['first']), int(request.GET['second'])
    except (KeyError, ValueError):
        return JsonResponse({'error': 'Select both years.'}, status=400)
    error = check_years(first, second)
    if error:
        return JsonResponse({'error': error}, status=400)
    return JsonResponse({'first': first, 'second': second})
