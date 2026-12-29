from django.urls import path

from . import views_dashboard, views_image, views_save, views_years

urlpatterns = [
    path('studies/save/', views_save.save_study_view),                            # IP-01, IP-02
    path('studies/<int:study_id>/image/', views_image.upload_image_view),         # IP-04
    path('studies/<int:study_id>/image/open/', views_image.open_image_view),      # IP-04
    path('studies/<int:study_id>/image/remove/', views_image.remove_image_view),  # IP-04
    path('studies/', views_dashboard.studies_view),      # AM-08
    path('years/', views_years.years_view),              # IP-03
    path('years/check/', views_years.check_years_view),  # IP-03
    # Shahzaib: IP-01, IP-02, IP-04
]
