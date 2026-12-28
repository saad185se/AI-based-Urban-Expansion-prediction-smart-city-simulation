from django.urls import path

from . import views_profile

urlpatterns = [
    path('logout/', views_profile.logout_view),    # AM-03
    path('profile/', views_profile.profile_view),  # AM-07
    # Saad: AM-01, AM-02, AM-08      Murtaza: AM-04, AM-05, AM-06
]
