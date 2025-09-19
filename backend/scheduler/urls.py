from django.urls import path
from . import views

urlpatterns = [
    path('providers/', views.providers_list),
    path('providers/<int:provider_id>/', views.provider_avail),
    path('appointments/', views.appointments_list),
    path('voice/', views.voice_webhook),
    path('gather/', views.gather),
    path('confirm/', views.confirm),
    path('book/', views.api_book),
]
