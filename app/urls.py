from django.urls import path
from . import views

urlpatterns = [
    path('api/v1/calculate-amperage/', views.calculate_amperage, name='calculate-amperage'),
    path('api/v1/calculate-amperage_application-amperage/', views.calculate_amperage_application_amperage, name='calculate-amperage_application-amperage'),
    path('api/health/', views.health_check, name='health-check'),
]