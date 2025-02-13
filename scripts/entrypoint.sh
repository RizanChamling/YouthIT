#!/bin/sh

# Debug: Print environment variables
echo "Debug: Environment variables"
echo "DJANGO_ENV: $DJANGO_ENV"
echo "DEBUG: $DEBUG"
echo "DJANGO_SECRET_KEY: $DJANGO_SECRET_KEY"
echo "DJANGO_ALLOWED_HOSTS: $DJANGO_ALLOWED_HOSTS"

# Export environment variables with defaults if not set
export DJANGO_ENV=${DJANGO_ENV:-development}
export DEBUG=${DEBUG:-1}
export DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY:-django-insecure-dev-key-789}
export DJANGO_ALLOWED_HOSTS=${DJANGO_ALLOWED_HOSTS:-localhost,127.0.0.1,0.0.0.0}

# Debug: Print environment variables after setting defaults
echo "After setting defaults:"
echo "DJANGO_ENV: $DJANGO_ENV"
echo "DEBUG: $DEBUG"
echo "DJANGO_SECRET_KEY: $DJANGO_SECRET_KEY"
echo "DJANGO_ALLOWED_HOSTS: $DJANGO_ALLOWED_HOSTS"

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Run command passed to docker run
exec "$@"
