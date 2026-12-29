"""IP-05 and IP-07: list the images of an analysis with their details, and remove one."""
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from studies.views_image import my_study

from .models import SatelliteImage
from .records import delete_record


@require_GET
def images_view(request, study_id):
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    return JsonResponse({'images': [{
        'id': i.id,
        'name': i.name,
        'size_mb': round(i.size / 1024 / 1024, 2),
        'year': i.year,
        'taken_on': i.taken_on,  # null when the date is not known
        'source': i.source,
        'uploaded_at': i.uploaded_at,
    } for i in study.images.all()]})


@require_POST
def remove_view(request, image_id):
    image = None
    if request.user.is_authenticated:
        image = SatelliteImage.objects.filter(study__owner=request.user, pk=image_id).first()
    if image is None:
        return JsonResponse({'error': 'This image does not exist.'}, status=400)
    delete_record(image)
    return JsonResponse({'message': 'Image removed.'})
