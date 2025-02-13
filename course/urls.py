from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'course'

urlpatterns = [
    # Course views
    path('', views.index, name='index'),
    path('my-course/', views.dashboard, name='dashboard'),
    path('payment/', views.payment, name='payment'),
    path('update-progress/', views.update_progress, name='update_progress'),
    path('section/<int:section_id>/', views.section_detail, name='section_detail'),
]
