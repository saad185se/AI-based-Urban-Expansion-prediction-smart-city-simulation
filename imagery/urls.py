from django.urls import path

from . import views

urlpatterns = [
    path('studies/<int:study_id>/images/', views.images_view),  # IP-05, IP-07
    path('images/<int:image_id>/remove/', views.remove_view),   # IP-07
]
