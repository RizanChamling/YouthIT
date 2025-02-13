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
                # Extract section ID from URL
                section_id = request.path.split('/')[-1]
                if section_id.isdigit():
                    section = CourseSection.objects.get(id=section_id)
                    progress, created = UserProgress.objects.get_or_create(
                        user=request.user,
                        section=section
                    )
                    
                    # Update time spent (add 10 seconds for each request)
                    progress.time_spent += 10
                    progress.save()
                    
                    # Check if minimum time requirement is met
                    if progress.time_spent >= section.minimum_time_seconds and not progress.completed:
                        progress.completed = True
                        progress.save()
            except (CourseSection.DoesNotExist, ValueError, IndexError):
                pass

        return response
