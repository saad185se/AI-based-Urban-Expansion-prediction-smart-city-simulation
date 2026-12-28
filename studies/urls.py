from django.urls import path

from . import views_years

urlpatterns = [
    path('years/', views_years.years_view),              # IP-03
    path('years/check/', views_years.check_years_view),  # IP-03
    # Shahzaib: IP-01, IP-02, IP-04
]
