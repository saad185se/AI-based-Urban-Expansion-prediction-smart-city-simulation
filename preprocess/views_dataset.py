"""IP-14: save the prepared dataset of an analysis."""
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from studies.views_image import my_study

from .raster import StepError
from .storage import save_dataset


@require_POST
def save_view(request, study_id):
    study = my_study(request, study_id)
    if study is None:
        return JsonResponse({'error': 'This analysis does not exist.'}, status=400)
    try:
        save_dataset(study)
    except StepError as e:
        return JsonResponse({'error': str(e)}, status=400)
    except OSError:
        return JsonResponse({'error': 'The dataset could not be written. Try again.'}, status=500)
    return JsonResponse({'message': 'Dataset saved.'})
