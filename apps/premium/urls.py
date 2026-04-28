from django.urls import path
from . import views

app_name = 'premium'

urlpatterns = [
    path('', views.premium_home, name='home'),
    path('dashboard/', views.premium_dashboard, name='dashboard'),
    path('enroll/<int:meeting_id>/', views.toggle_enrollment, name='toggle_enrollment'),
    path('regimes/', views.regimes, name='regimes'),
    path('souscrire/', views.subscribe, name='subscribe'),
    path('resilier/', views.cancel_subscription, name='cancel'),
]
