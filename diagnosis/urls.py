from django.urls import path
from . import views

urlpatterns = [
    path('start/', views.diagnostic_session_view, name='diagnostic_session'),
    path('result/', views.diagnostic_result_view, name='diagnostic_result'),
]