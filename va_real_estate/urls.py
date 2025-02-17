from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from course.views import CustomLoginView

urlpatterns = [
     path('api/', include('api.urls')),  # ✅ API URLs
    path('course/', include(('course.urls', 'course'), namespace='course')),
    path('api/v1/', include(('api.urls', 'api'), namespace='v1')),

    path('admin/', admin.site.urls),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='course:index'), name='logout'),
    # Password reset URLs
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='course/password_reset_form.html'), 
         name='password_reset'),
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(template_name='course/password_reset_done.html'), 
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(template_name='course/password_reset_confirm.html'), 
         name='password_reset_confirm'),
    path('reset/done/', 
         auth_views.PasswordResetCompleteView.as_view(template_name='course/password_reset_complete.html'), 
         name='password_reset_complete'),
    # API URLs - Version 1
]

if settings.DEBUG:
    urlpatterns += [
        path('__debug__/', include('debug_toolbar.urls')),
    ] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
