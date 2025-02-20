
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.middleware.csrf import get_token
from django.core.serializers.json import DjangoJSONEncoder
import json
from django.views.decorators.csrf import csrf_protect
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout, views as auth_views
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from django.conf import settings
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q, Max, Case, When, BooleanField
from django.utils import timezone
from django.template.response import TemplateResponse
from django.urls import reverse
import stripe
import json
import os
from .utils import generate_certificate, send_completion_email
from .logging_utils import (
    log_view_access,
    log_timer_event,
    log_sidebar_event,
    log_quiz_event,
    log_error
)

from .models import (
    CourseSection,
    Quiz,
    Question,
    Choice,
    UserProfile,
    UserProgress,
    QuizAttempt,
    Payment,
    Certificate
)

def index(request):
    # Only redirect to dashboard if user is authenticated, has paid, and came from login
    if (request.user.is_authenticated and 
        request.user.userprofile.has_paid and 
        request.GET.get('from') == 'login'):
        return redirect('course:dashboard')
    return render(request, 'course/index.html', {'active_page': 'home'})

def payment(request):
    stripe_publishable_key = os.getenv('STRIPE_PUBLISHABLE_KEY')
    course_price = 249  # TODO: Get this from a database or config
    return render(request, 'course/payment.html', {
        'stripe_publishable_key': stripe_publishable_key,
        'course_price': course_price
    })

@csrf_exempt
def frontend_log(request):
    try:
        data = json.loads(request.body)
        print(f"[Frontend Log] {data}")  # Log it for debugging
        return JsonResponse({"status": "success"})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)

@login_required
@log_view_access
def dashboard(request):
    try:
        print("Entering dashboard view")
        # Check if user has paid
        print("Checking if user has paid")
        if not request.user.userprofile.has_paid:
            log_error('payment_required', 'User attempted to access dashboard without payment', request.user)
            messages.error(request, 'Please purchase the course to access this content.')
            return redirect('login')
        print("User has paid")

        print("Getting sections")
        sections = CourseSection.objects.all().prefetch_related('quizzes')
        print(f"Sections: {sections}")

        # Get progress for all sections
        print("Getting user progress")
        progress_data = UserProgress.objects.filter(user=request.user)
        progress_dict = {p.section_id: p for p in progress_data}
        print(f"Progress data: {progress_data}, Progress dict: {progress_dict}")

        # Calculate overall progress
        print("Calculating overall progress")
        total_sections = sections.count()
        completed_sections = progress_data.filter(completed=True).count()
        progress_percentage = (completed_sections / total_sections * 100) if total_sections > 0 else 0
        print(f"Total sections: {total_sections}, Completed sections: {completed_sections}, Progress percentage: {progress_percentage}")

        # Get current section
        print("Getting current section")
        current_section = None
        if request.GET.get('section'):
            current_section = get_object_or_404(CourseSection, id=request.GET.get('section'))
            log_sidebar_event(request.user, 'section_selected', {
                'section_id': current_section.id,
                'section_title': current_section.title
            })
            print(f"Current section (from GET): {current_section}")
        else:
            # Find first incomplete section or last section
            for section in sections:
                if section.id not in progress_dict or not progress_dict[section.id].completed:
                    current_section = section
                    break
            if not current_section and sections:
                current_section = sections.first() # Start with the first section
            print(f"Current section (from loop): {current_section}")

        # Calculate prev_section_completed
        print("Calculating prev_section_completed")
        prev_section_completed = True  # Default to True for the first section
        if current_section != sections.first():
            # Find the previous section based on order
            prev_section = CourseSection.objects.filter(order__lt=current_section.order).order_by('-order').first()
            if prev_section:
                # Check if the previous section is completed
                prev_progress = progress_dict.get(prev_section.id)
                prev_section_completed = prev_progress and prev_progress.completed
            else:
                prev_section_completed = False # Should not usually happen, but handle just in case
        print(f"Prev section completed: {prev_section_completed}")


        # Attach progress and availability to sections
        print("Attaching progress and availability to sections")
        last_completed = True  # First section is always available
        for section in sections:
            # Attach progress
            section.progress = progress_dict.get(section.id)
            if section.progress:
                section.progress.time_percentage = min(
                    (section.progress.time_spent / section.minimum_time_seconds * 100),
                    100
                )
                minutes = section.progress.time_spent // 60
                seconds = section.progress.time_spent % 60
                section.progress.time_spent_display = f"{minutes}m {seconds}s"

            # Determine availability
            section.available = last_completed
            if section.progress and section.progress.completed:
                # If this section is completed, next section becomes available
                last_completed = True
            else:
                # If this section is not completed, subsequent sections are locked
                last_completed = False
        print("Progress and availability attached")

        # Prepare timer configuration if there's a current section
        print("Preparing timer configuration")
        # ✅ FIXED CODE
        timer_config = None
        if current_section:
            current_progress = progress_dict.get(current_section.id, None)  # ✅ Default to None
            log_timer_event(request.user, current_section.id if current_section else None, 'creating_timer_config', 0, {
                'raw_values': {
                    'minimum_time_seconds': current_section.minimum_time_seconds if current_section else None,
                    'time_spent': current_progress.time_spent if current_progress else 0,  # ✅ No more error
                    'section_id': current_section.id if current_section else None,
                    'completed': bool(current_progress and current_progress.completed)
                }
            })

            timer_config = {
    'minTimeRequired': current_section.minimum_time_seconds,
    'initialTimeSpent': current_progress.time_spent if current_progress else 0,  # ✅ Fixed
    'sectionId': current_section.id,
    'csrfToken': get_token(request),
    'username': request.user.username,
    'isCompleted': bool(current_progress and current_progress.completed),
    'required_minutes': current_section.minimum_time_seconds // 60,
    'time_spent': current_progress.time_spent if current_progress else 0  # ✅ Fixed
}


        print(f"Timer config: {timer_config}")

        print("Creating context")
        context = {
            'sections': sections,
            'current_section': current_section,
            'progress_percentage': round(progress_percentage, 1),
            'active_page': 'dashboard',
            'timer_config': timer_config,
            'prev_section_completed': prev_section_completed,  # Pass to the template
            'required_minutes': current_section.minimum_time_seconds // 60,
            'time_spent': current_progress.time_spent if current_progress else 0  # ✅ Fixed

        }
        print(f"Context: {context}")

        log_timer_event(request.user, current_section.id if current_section else None, 'dashboard_loaded', 0, {
            'timer_config': timer_config
        })

        log_timer_event(request.user, current_section.id if current_section else None, 'dashboard_context', 0, {
            'timer_config': timer_config
        })

        print("Rendering template")
        return TemplateResponse(request, 'course/dashboard.html', context)
    except Exception as e:
        log_error('dashboard_error', str(e), request.user)
        print(f"Exception in dashboard view: {e}")
        messages.error(request, 'An error occurred while loading the dashboard.')
        return redirect('course:index')

@login_required
@csrf_protect
@require_POST
def update_progress(request):
    try:
        # ✅ Parse JSON request body
        data = json.loads(request.body)
        print(f"[✅ DEBUG] Received POST: {data}")

        # ✅ Fetch the section
        section = get_object_or_404(CourseSection, id=data.get('section_id'))

        # ✅ Fetch or create user progress record
        progress, created = UserProgress.objects.get_or_create(user=request.user, section=section)

        new_time_spent = int(data.get('time_spent', 0))

        if new_time_spent < 0:
            return JsonResponse({'status': 'error', 'message': 'Time spent cannot be negative'}, status=400)

        updated = False  # Flag to track if changes were made

        # ✅ Ensure progress is increasing correctly
        if new_time_spent > progress.time_spent:
            progress.time_spent = new_time_spent
            updated = True
            print(f"[✅ DEBUG] Updating time_spent to {new_time_spent}")
        else:
            print(f"[⚠️ WARNING] Ignoring lower time_spent: {new_time_spent} (current: {progress.time_spent})")

        # ✅ Mark as completed if minimum time is met
        next_section_url = None
        if progress.time_spent >= section.minimum_time_seconds and not progress.completed:
            progress.completed = True
            updated = True
            print(f"[✅ DEBUG] Section {section.id} marked as COMPLETED!")

            # ✅ Get the next section
            next_section = CourseSection.objects.filter(order__gt=section.order).order_by('order').first()
            if next_section:
                next_section_url = reverse('course:dashboard') + f'?section={next_section.id}'
                print(f"[✅ DEBUG] Next section URL: {next_section_url}")

        if updated:
            progress.save()
            print(f"[✅ DEBUG] Progress Saved: time_spent={progress.time_spent}, completed={progress.completed}")
            return JsonResponse({
                'status': 'success',
                'time_spent': progress.time_spent,
                'completed': progress.completed,
                'next_section_url': next_section_url  # ✅ Include the next section URL
            })
        else:
            print("[ℹ️ DEBUG] No changes in progress data.")
            return JsonResponse({
                'status': 'no_change',
                'time_spent': progress.time_spent,
                'completed': progress.completed,
                'message': 'No updates needed',
                'next_section_url': next_section_url  # ✅ Include the next section URL even if no change
            }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON format'}, status=400)

    except KeyError:
        return JsonResponse({'status': 'error', 'message': 'Missing required fields'}, status=400)

    except Exception as e:
        print(f"[ERROR] ❌ Progress Update Failed: {e}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)



@login_required
@log_view_access
def section_detail(request, section_id):
    section = get_object_or_404(CourseSection, id=section_id)

    progress, created = UserProgress.objects.get_or_create(user=request.user, section=section)

    # ✅ Ensure progress time is correct
    print(f"[DEBUG] Loaded Time Spent: {progress.time_spent}")

    # Check if user has paid
    if not request.user.userprofile.has_paid:
        log_error('payment_required', 'User attempted to access section without payment', request.user)
        messages.error(request, 'Please purchase the course to access this content.')
        return redirect('login')

    # Get user progress for this section
    try:
        progress = UserProgress.objects.get(user=request.user, section=section)
    except UserProgress.DoesNotExist:
        progress = UserProgress.objects.create(user=request.user, section=section)

        print(f"[DEBUG] Section: {section.title}, Minimum Time Required (DB): {section.minimum_time_seconds}")  # ✅ LOG

    # Calculate prev_section_completed
    prev_section_completed = True  # Default to True for the first section
    prev_section = CourseSection.objects.filter(order__lt=section.order).order_by('-order').first()
    if prev_section:
        try:
            prev_progress = UserProgress.objects.get(user=request.user, section=prev_section)
            prev_section_completed = prev_progress.completed
        except UserProgress.DoesNotExist:
            prev_section_completed = False

    # Check if quiz is passed
    quiz_passed = True
    if section.quizzes.exists():
        quiz = section.quizzes.first()
        try:
            latest_attempt = QuizAttempt.objects.filter(user=request.user, quiz=quiz).latest('attempt_time')
            quiz_passed = latest_attempt.score >= quiz.passing_score
        except QuizAttempt.DoesNotExist:
            quiz_passed = False

    # Get next and previous sections
    next_section = CourseSection.objects.filter(order__gt=section.order).order_by('order').first()
    # prev_section calculated above

    # Calculate required minutes from minimum_time_seconds
    required_minutes = section.minimum_time_seconds // 60

    log_timer_event(request.user, section.id, 'section_detail_values', 0, {
        'required_minutes': required_minutes,
        'minimum_time_seconds': section.minimum_time_seconds,
        'section_id': section.id
    })

    try:
        # Ensure `required_minutes` is computed properly
        required_minutes = section.minimum_time_seconds // 60

        timer_config = {
            "minTimeRequired": int(section.minimum_time_seconds),
            "initialTimeSpent": progress.time_spent,  # ✅ Load stored progress
            "sectionId": int(section.id),
            "csrfToken": get_token(request),
            "username": str(request.user.username),
            "isCompleted": bool(progress.completed) if progress else False,
            "required_minutes": int(required_minutes)  # ✅ Ensure it's included
        }

        print("🚀 Timer Config Before JSON:", timer_config)  # ✅ Debugging

        # Convert to JSON string
        timer_config_json = json.dumps(timer_config, indent=4, ensure_ascii=False)

    except Exception as e:
        log_error('timer_config_error', str(e), request.user)
        timer_config_json = '{}'  # Provide empty config on error

    # Calculate time-related values
    progress_percentage = min((progress.time_spent / section.minimum_time_seconds) * 100, 100) if section.minimum_time_seconds > 0 else 0
    minutes_spent = progress.time_spent // 60
    seconds_spent = progress.time_spent % 60

    # Log detailed timing information
    log_timer_event(request.user, section.id, 'time_calculations', progress.time_spent, {
        'progress_percentage': progress_percentage,
        'minutes_spent': minutes_spent,
        'seconds_spent': seconds_spent,
        'required_minutes': required_minutes,
        'minimum_time_seconds': section.minimum_time_seconds,
        'time_spent': progress.time_spent
    })

    context = {
        'section': section,
        'next_section': next_section,
        'prev_section': prev_section,
        'user_progress': progress,
        'timer_config': timer_config_json,
        'debug': True,  # Temporarily force debug to true to see debug info
        'progress_percentage': round(progress_percentage, 1),
        'minutes_spent': minutes_spent,
        'seconds_spent': seconds_spent,
        'prev_section_completed': prev_section_completed,
        'quiz_passed': quiz_passed,
        'quiz_passed': quiz_passed,
        'required_minutes': required_minutes , # Add required_minutes to context
        'time_spent': progress.time_spent
    }

    # Log timer initialization data
    log_timer_event(request.user, section.id, 'timer_initialization', progress.time_spent, {
        'required_minutes': required_minutes,
        'minimum_time_seconds': section.minimum_time_seconds,
        'progress_time_spent': progress.time_spent,
        'timer_config': timer_config
    })

    log_timer_event(request.user, section.id, 'section_detail_loaded', 0, {
        'timer_config': timer_config
    })

    print("🚀 Timer Config (Before Passing to Template):", json.dumps(timer_config, indent=4))
    return render(request, 'course/detail.html', {
        'section': section,
        'user_progress': progress,
        'timer_config': timer_config,
        'progress_percentage': min((progress.time_spent / section.minimum_time_seconds) * 100, 100),
        'minutes_spent': progress.time_spent // 60,
        'seconds_spent': progress.time_spent % 60
    })

@login_required
def get_progress(request):
    try:
        section_id = request.GET.get('section_id')
        section = get_object_or_404(CourseSection, id=section_id)
        progress = UserProgress.objects.get(user=request.user, section=section)

        print(f"[DEBUG] ✅ Returning Stored Progress: {progress.time_spent}")

        return JsonResponse({'status': 'success', 'time_spent': progress.time_spent, 'completed': progress.completed})
    except UserProgress.DoesNotExist:
        print("[DEBUG] ⚠️ No Stored Progress Found, returning 0")
        return JsonResponse({'status': 'success', 'time_spent': 0, 'completed': False})




class CustomLoginView(auth_views.LoginView):
    template_name = 'course/login.html'
    
    def get_success_url(self):
        url = super().get_success_url()
        # Add from=login parameter to the redirect URL
        if '?' in url:
            url += '&from=login'
        else:
            url += '?from=login'
        return url

# ... (rest of the views remain unchanged)
