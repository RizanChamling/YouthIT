from django.utils import timezone
from django.contrib.auth.models import User
from .models import UserProgress, CourseSection

class UserActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        if request.user.is_authenticated and request.path.startswith('/course/section/'):
            try:
                section_id = request.path.split('/')[-1]
                if section_id.isdigit():
                    section = CourseSection.objects.get(id=section_id)
                    progress, created = UserProgress.objects.get_or_create(user=request.user, section=section)

                    # ❌ REMOVE AUTO-INCREMENT
                    # progress.time_spent += 10  

                    # ✅ Let `update_progress()` handle updates
                    progress.save()
                    
                    # ✅ Ensure completion logic is handled correctly
            except (CourseSection.DoesNotExist, ValueError, IndexError):
                pass

        return response
