from django.urls import path
from . import views 

app_name = 'course'  # ✅ Correct

urlpatterns = [
    path('', views.index, name='index'),
    path('my-course/', views.dashboard, name='dashboard'),
    path('payment/', views.payment, name='payment'),
    path("update_progress/", views.update_progress, name="update_progress"),  
    path('section/<int:section_id>/', views.section_detail, name='section_detail'),
    path('api/log/frontend/', views.frontend_log, name='frontend_log'),
    path('submit_quiz/<int:quiz_id>/', views.submit_quiz, name='submit_quiz'),  
]
