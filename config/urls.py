from django.conf import settings
from django.contrib import admin
from django.shortcuts import render
from django.urls import include, path, re_path
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.static import serve


@ensure_csrf_cookie
def home(request):
    """Open the frontend. The cookie lets JavaScript send safe POST requests."""
    return render(request, 'index.html')


urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls')),
    path('api/', include('studies.urls')),
    path('api/', include('landcover.urls')),
    path('api/', include('imagery.urls')),
    path('api/', include('preprocess.urls')),
]
# Frontend files: only these three folders can be opened
for folder in ['css', 'js', 'vendor']:
    urlpatterns.append(re_path(rf'^{folder}/(?P<path>.+)$', serve, {'document_root': settings.BASE_DIR / folder}))
