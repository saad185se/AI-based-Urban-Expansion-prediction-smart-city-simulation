from django.urls import path

from . import views_dashboard, views_years

urlpatterns = [
    path('studies/', views_dashboard.studies_view),  # AM-08
    path('years/', views_years.years_view),              # IP-03
    path('years/check/', views_years.check_years_view),  # IP-03
    # Shahzaib: IP-01, IP-02, IP-04
]