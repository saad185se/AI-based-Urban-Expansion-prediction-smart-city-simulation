from django.urls import path

from . import views_auth, views_profile

urlpatterns = [
    path('signup/', views_auth.signup_view),  # AM-01
    path('login/', views_auth.login_view),    # AM-02
    path('logout/', views_profile.logout_view),    # AM-03
    path('profile/', views_profile.profile_view),  # AM-07
    # Saad: AM-01, AM-02, AM-08      Murtaza: AM-04, AM-05, AM-06
]