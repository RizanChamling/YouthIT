from django.conf import settings

def stripe_context(request):
    import logging
    logger = logging.getLogger('course')
    logger.info(f'Loading Stripe publishable key: {settings.STRIPE_PUBLISHABLE_KEY}')
    return {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY
    }

def version_context(request):
    version = getattr(settings, 'VERSION', 'Unknown')
    branch = getattr(settings, 'BRANCH_NAME', 'Unknown')
    is_dev = getattr(settings, 'DJANGO_ENV', 'development') == 'development'
    
    return {
        'APP_VERSION': version,
        'APP_BRANCH': branch,
        'IS_DEV': is_dev
    }
