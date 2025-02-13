import logging
from functools import wraps
from time import time
from django.utils import timezone

# Get loggers
dashboard_logger = logging.getLogger('dashboard')
frontend_logger = logging.getLogger('frontend')

def log_view_access(view_func):
    """Decorator to log view access with timing information"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        start_time = time()
        
        # Log request information
        dashboard_logger.info(f"View accessed: {view_func.__name__}", extra={
            'user_id': request.user.id if request.user.is_authenticated else None,
            'username': request.user.username if request.user.is_authenticated else None,
            'path': request.path,
            'method': request.method,
            'timestamp': timezone.now().isoformat(),
            'user_agent': request.META.get('HTTP_USER_AGENT', 'Unknown'),
            'ip_address': request.META.get('REMOTE_ADDR', 'Unknown'),
        })
        
        # Execute view
        response = view_func(request, *args, **kwargs)
        
        # Calculate execution time
        execution_time = (time() - start_time) * 1000  # Convert to milliseconds
        
        # Log response information
        dashboard_logger.info(f"View completed: {view_func.__name__}", extra={
            'execution_time_ms': execution_time,
            'status_code': response.status_code,
            'user_id': request.user.id if request.user.is_authenticated else None,
            'timestamp': timezone.now().isoformat(),
        })
        
        return response
    return wrapper

def log_timer_event(user, section_id, event_type, time_spent=None, extra_data=None):
    """Utility function to log timer-related events"""
    log_data = {
        'user_id': user.id,
        'username': user.username,
        'section_id': section_id,
        'event_type': event_type,
        'timestamp': timezone.now().isoformat(),
    }
    
    if time_spent is not None:
        log_data['time_spent'] = time_spent
    
    if extra_data:
        log_data.update(extra_data)
    
    dashboard_logger.info(f"Timer event: {event_type}", extra=log_data)

def log_sidebar_event(user, event_type, extra_data=None):
    """Utility function to log sidebar-related events"""
    log_data = {
        'user_id': user.id,
        'username': user.username,
        'event_type': event_type,
        'timestamp': timezone.now().isoformat(),
    }
    
    if extra_data:
        log_data.update(extra_data)
    
    dashboard_logger.info(f"Sidebar event: {event_type}", extra=log_data)

def log_quiz_event(user, quiz_id, event_type, score=None, extra_data=None):
    """Utility function to log quiz-related events"""
    log_data = {
        'user_id': user.id,
        'username': user.username,
        'quiz_id': quiz_id,
        'event_type': event_type,
        'timestamp': timezone.now().isoformat(),
    }
    
    if score is not None:
        log_data['score'] = score
    
    if extra_data:
        log_data.update(extra_data)
    
    dashboard_logger.info(f"Quiz event: {event_type}", extra=log_data)

def log_error(error_type, error_message, user=None, extra_data=None):
    """Utility function to log errors"""
    log_data = {
        'error_type': error_type,
        'timestamp': timezone.now().isoformat(),
    }
    
    if user and user.is_authenticated:
        log_data.update({
            'user_id': user.id,
            'username': user.username,
        })
    
    if extra_data:
        log_data.update(extra_data)
    
    dashboard_logger.error(f"Error: {error_message}", extra=log_data)
