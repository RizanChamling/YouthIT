from django.urls import path, include
from .views import FrontendLogView

urlpatterns = [
    path('log/frontend/', FrontendLogView.as_view(), name='frontend-log'),
    path('course/', include(('course.urls', 'course_api'), namespace="course_api")),  # ✅ Different namespace
]
