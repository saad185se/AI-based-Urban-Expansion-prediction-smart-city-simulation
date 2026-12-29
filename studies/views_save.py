"""IP-01 (zone), IP-02 (boundary): check and save an analysis."""
import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Study
from .views_years import check_years

# Lahore on the map: smallest and largest longitude and latitude
WEST, EAST, SOUTH, NORTH = 73.90, 74.75, 31.05, 31.80


def check_boundary(boundary):
    """IP-02: return an error message, or None when the GeoJSON polygon is fine."""
    try:
        if boundary['geometry']['type'] != 'Polygon':
            return 'The boundary must be a polygon.'
        ring = boundary['geometry']['coordinates'][0]
        points = [(float(lng), float(lat)) for lng, lat in ring]
    except (KeyError, IndexError, TypeError, ValueError):
        return 'The boundary is not valid GeoJSON.'
    if len(points) < 4 or points[0] != points[-1]:
        return 'The boundary needs at least 3 points and must be closed.'
    if not all(WEST <= lng <= EAST and SOUTH <= lat <= NORTH for lng, lat in points):
        return 'The boundary must be inside Lahore.'
    return None


@require_POST
def save_study_view(request):
    """Save a new analysis, or change one that the user already has."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Log in first.'}, status=401)
    data = json.loads(request.body)
    name = data.get('name', '').strip()
    area = data.get('area')
    boundary = data.get('boundary') if area == 'custom' else None

    if not name or len(name) > 50:
        return JsonResponse({'error': 'Enter a project name of up to 50 letters.'}, status=400)
    if area not in dict(Study.AREAS):
        return JsonResponse({'error': 'Select a study area from the list.'}, status=400)
    error = check_years(data.get('first_year', 0), data.get('second_year', 0))
    if not error and area == 'custom':
        error = check_boundary(boundary)
    if error:
        return JsonResponse({'error': error}, status=400)

    study = Study(owner=request.user)
    if data.get('id'):
        study = Study.objects.filter(owner=request.user, pk=data['id']).first()
        if study is None:
            return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    study.name = name
    study.area = area
    study.boundary = boundary
    study.first_year = data['first_year']
    study.second_year = data['second_year']
    study.save()
    return JsonResponse({'id': study.id})
