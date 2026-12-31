from django.urls import path

from . import views_dataset

urlpatterns = [
    path('studies/<int:study_id>/dataset/save/', views_dataset.save_view),  # IP-14
]
