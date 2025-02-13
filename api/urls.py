from django.urls import path
from .views import FrontendLogView

urlpatterns = [
    path('log/frontend/', FrontendLogView.as_view(), name='frontend-log'),
]
