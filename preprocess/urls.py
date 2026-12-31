from django.urls import path

from . import views_dataset, views_prepare

urlpatterns = [
    path('studies/<int:study_id>/prepare/', views_prepare.state_view),                                   # IP-08
    path('studies/<int:study_id>/prepare/run/', views_prepare.run_view),                                 # IP-08
    path('studies/<int:study_id>/prepared/<int:year>/<slug:layer>/', views_prepare.picture_view),        # IP-13
    path('studies/<int:study_id>/dataset/save/', views_dataset.save_view),                               # IP-14
]
