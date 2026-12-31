"""IP-08 and IP-13: prepare the images of an analysis and show the result on the map."""
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from studies.views_image import my_study

from .pipeline import run
from .preview import LAYERS, picture
from .storage import is_prepared, place, read, years


@require_GET
def state_view(request, study_id):
    """What the page needs when it opens."""
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    images = [study.images.filter(year=year).first() for year in years(study)]
    datasets = list(study.datasets.filter(year__in=years(study)))
    return JsonResponse({
        'images': [{'year': year, 'name': i.name if i else None} for year, i in zip(years(study), images)],
        'prepared': is_prepared(study),
        'saved_at': datasets[0].saved_at if len(datasets) == 2 else None,
    })


@require_POST
def run_view(request, study_id):
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    steps, error = run(study)
    return JsonResponse({'steps': steps, 'status': 'Failed' if error else 'Completed'})


@require_GET
def picture_view(request, study_id, year, layer):
    study = my_study(request, study_id)
    if study is None or year not in years(study) or layer not in LAYERS:
        return JsonResponse({'error': 'This picture does not exist.'}, status=400)
    path = place('prepared', study, year)
    if not path.exists():
        return JsonResponse({'error': 'Prepare the images first.'}, status=400)
    image, bounds = picture(read(path), layer)
    return JsonResponse({'picture': image, 'bounds': bounds})
