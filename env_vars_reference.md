# Environment Variables Reference

This document provides a reference for required environment variables in different environments.

## Development Environment (.env.dev)

```bash
# Environment
DJANGO_ENV=development
DEBUG=1
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

# Database
SQL_ENGINE=django.db.backends.postgresql
SQL_DATABASE=va_real_estate_dev
SQL_USER=postgres
SQL_PASSWORD=postgres
SQL_HOST=db
SQL_PORT=5432

# Stripe
STRIPE_PUBLISHABLE_KEY=your-publishable-key
STRIPE_SECRET_KEY=your-secret-key
STRIPE_WEBHOOK_SECRET=your-webhook-secret

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=Blue Sky Online Real Estate School <noreply@blueskyonlinerealestateschool.com>
```

## Production Environment (.env.prod)

```bash
# Environment
DJANGO_ENV=production
DEBUG=0
DJANGO_SECRET_KEY=your-secure-secret-key-here
DJANGO_ALLOWED_HOSTS=your-domain.com

# Database
SQL_ENGINE=django.db.backends.postgresql
SQL_DATABASE=va_real_estate_prod
SQL_USER=your-db-user
SQL_PASSWORD=your-secure-password
SQL_HOST=your-db-host
SQL_PORT=5432

# Stripe
STRIPE_PUBLISHABLE_KEY=your-live-publishable-key
STRIPE_SECRET_KEY=your-live-secret-key
STRIPE_WEBHOOK_SECRET=your-live-webhook-secret

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-production-email@gmail.com
EMAIL_HOST_PASSWORD=your-production-app-password
DEFAULT_FROM_EMAIL=Blue Sky Online Real Estate School <noreply@blueskyonlinerealestateschool.com>
```

## Version Control Information
These variables are automatically set by the build script (scripts/build.sh):

```bash
# Git Information
GIT_SHA         # Set automatically to the current commit hash
GIT_BRANCH      # Set automatically to the current branch or tag name
```

## Usage

1. Copy the appropriate template above into a new file:
   - Development: `.env.dev`
   - Production: `.env.prod`

2. Replace all placeholder values with your actual configuration

3. Ensure the file is not tracked in Git (it should be in .gitignore)

4. The build script (scripts/build.sh) will automatically:
   - Detect the current Git branch/tag and commit hash
   - Set GIT_SHA and GIT_BRANCH environment variables
   - Pass these to Docker during build

5. The Django application will then:
   - Read these environment variables
   - Display version information in the footer:
     - Development: "Dev Build on branch: v0.021-branch (commit: abc123)"
     - Production: "Release: v0.021 (commit: abc123)"
