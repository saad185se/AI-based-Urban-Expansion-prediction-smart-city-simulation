"""IP-04: upload, open and remove the satellite image of an analysis."""
from django.http import FileResponse, JsonResponse
from django.views.decorators.http import require_GET, require_POST

from imagery.records import add_record, delete_record
from preprocess.validate import check_upload

from .models import Study

MAX_SIZE = 100 * 1024 * 1024  # 100 MB
TIFF_STARTS = (b'II*\x00', b'MM\x00*', b'II+\x00', b'MM\x00+')  # every TIFF file starts like this


def my_study(request, study_id):
    """The analysis, but only when it belongs to the logged-in user."""
    if not request.user.is_authenticated:
        return None
    return Study.objects.filter(owner=request.user, pk=study_id).first()


@require_POST
def upload_image_view(request, study_id):
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    file = request.FILES.get('image')
    if file is None:
        return JsonResponse({'error': 'Choose a file.'}, status=400)
    if not file.name.lower().endswith(('.tif', '.tiff')):
        return JsonResponse({'error': 'Only .tif and .tiff files are supported.'}, status=400)
    if file.size > MAX_SIZE:
        return JsonResponse({'error': 'The file is larger than 100 MB.'}, status=400)
    if file.read(4) not in TIFF_STARTS:
        return JsonResponse({'error': 'This is not a real TIFF image.'}, status=400)
    file.seek(0)
    error = check_upload(file)  # IP-06: map location and bands
    if error:
        return JsonResponse({'error': error}, status=400)

    study.image = file
    study.save()
    year = request.POST.get('year', '')
    add_record(study, file, int(year) if year.isdigit() else None)  # IP-05, IP-07
    return JsonResponse({'message': 'Image saved.'})


@require_GET
def open_image_view(request, study_id):
    study = my_study(request, study_id)
    if study is None or not study.image:
        return JsonResponse({'error': 'There is no image.'}, status=404)
    return FileResponse(study.image.open('rb'), as_attachment=True)


@require_POST
def remove_image_view(request, study_id):
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    newest = study.images.first()
    if newest:
        delete_record(newest)  # IP-07: the image on the map is always the newest
    else:
        study.image.delete(save=True)
    return JsonResponse({'message': 'Image removed.'})
