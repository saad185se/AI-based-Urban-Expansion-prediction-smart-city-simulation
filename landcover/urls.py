from django.urls import path

from . import views

urlpatterns = [
    path('classes/', views.classes_view),  # LC-01
]
