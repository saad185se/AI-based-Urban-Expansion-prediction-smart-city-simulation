from django.urls import path

from . import views_auth, views_password, views_profile, views_users

urlpatterns = [
    path('password-reset/', views_password.ask_reset_view),              # AM-04
    path('password-reset/confirm/', views_password.confirm_reset_view),  # AM-04
    path('users/', views_users.users_view),                              # AM-05, AM-06
    path('users/<int:user_id>/toggle/', views_users.toggle_user_view),   # AM-05, AM-06
    path('signup/', views_auth.signup_view),      # AM-01
    path('login/', views_auth.login_view),        # AM-02
    path('logout/', views_profile.logout_view),    # AM-03
    path('profile/', views_profile.profile_view),  # AM-07
    # Saad: AM-01, AM-02, AM-08      Murtaza: AM-04, AM-05, AM-06
]
