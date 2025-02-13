#!/usr/bin/env python3
import os
import sys
import django

# Add the project directory to the Python path
project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_dir)

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'va_real_estate.settings')
django.setup()

# Update settings for testing
from django.conf import settings
settings.ALLOWED_HOSTS.append('testserver')

from django.test import Client
from django.contrib.auth.models import User
from course.models import CourseSection, UserProfile, UserProgress

def check_template_rendering():
    try:
        # Create a test client
        client = Client()
        
        # Get or create a test user
        user, created = User.objects.get_or_create(
            username='test_user',
            defaults={'email': 'test@example.com'}
        )
        if created:
            user.set_password('test_password')
            user.save()
            # Ensure user has a profile and has paid
            profile = UserProfile.objects.get(user=user)
            profile.has_paid = True
            profile.save()
        
        # Get Section 1 and print its details
        section = CourseSection.objects.get(order=1)
        print("\nSection details:")
        print(f"ID: {section.id}")
        print(f"Title: {section.title}")
        print(f"Order: {section.order}")
        print(f"Minimum time (seconds): {section.minimum_time_seconds}")
        
        # Get or create user progress
        progress, created = UserProgress.objects.get_or_create(
            user=user,
            section=section
        )
        print("\nProgress details:")
        print(f"Time spent: {progress.time_spent}")
        print(f"Completed: {progress.completed}")
        print(f"Created now: {created}")
        
        # Force login
        client.force_login(user)
        
        # Create a session to maintain cookies
        import requests
        session = requests.Session()
        
        # First get the login page to extract CSRF token
        login_url = 'http://localhost:8081/login/'
        print("\nGetting login page for CSRF token...")
        try:
            login_page = session.get(login_url, timeout=10)
            print(f"Got login page with status code: {login_page.status_code}")
        except requests.exceptions.Timeout:
            print("Timeout getting login page")
            return
        except requests.exceptions.RequestException as e:
            print(f"Error getting login page: {e}")
            return
        
        # Extract CSRF token
        import re
        csrf_token = None
        csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', login_page.text)
        if csrf_match:
            csrf_token = csrf_match.group(1)
            print("Found CSRF token")
        else:
            print("CSRF token not found in login page")
            return
            
        # Now login with CSRF token
        login_data = {
            'username': 'test_user',
            'password': 'test_password',
            'csrfmiddlewaretoken': csrf_token
        }
        print("\nAttempting to login...")
        try:
            login_response = session.post(login_url, data=login_data, headers={
                'Referer': login_url
            }, timeout=10)
            print(f"Full login response headers: {dict(login_response.headers)}")
        except requests.exceptions.Timeout:
            print("Timeout during login")
            return
        except requests.exceptions.RequestException as e:
            print(f"Error during login: {e}")
            return
        print(f"Login response status code: {login_response.status_code}")
        
        # Print the login response URL to see where we were redirected
        print(f"Login redirected to: {login_response.url}")
        
        # Now get the section page using the authenticated session
        url = f'http://localhost:8081/section/{section.id}/'
        print(f"\nTrying URL: {url}")
        response = session.get(url, timeout=10)
        print(f"Response status code: {response.status_code}")
        if response.status_code != 200:
            print(f"Response content: {response.text}")
            
        if response.status_code == 200:
            # Print the rendered content
            print("\nRendered template content:")
            print("-------------------------")
            content = response.content.decode('utf-8')
            print("First 500 characters of content:")
            print(content[:500])
            
            # Look for specific elements
            print("\nChecking timer-related elements:")
            print("--------------------------------")
            
            # Check for timer configuration
            if 'timerConfig' in content:
                print("✓ Timer configuration found")
                # Try to find the actual config
                import re
                config_match = re.search(r'<script id="timerConfig" type="application/json">(.*?)</script>', content, re.DOTALL)
                if config_match:
                    print("Timer config content:", config_match.group(1))
            else:
                print("✗ Timer configuration not found")
            
            # Check for required minutes display
            if 'Required:' in content:
                print("✓ Required minutes element found")
                # Try to find the actual value
                import re
                required_match = re.search(r'Required: (\d+) minutes', content)
                if required_match:
                    print("Required minutes value:", required_match.group(1))
            else:
                print("✗ Required minutes element not found")
            
            # Check for progress elements
            if 'timeProgress' in content:
                print("✓ Progress bar element found")
            else:
                print("✗ Progress bar element not found")
            
            if 'timeSpent' in content:
                print("✓ Time spent element found")
            else:
                print("✗ Time spent element not found")
            
            if 'progressPercent' in content:
                print("✓ Progress percentage element found")
            else:
                print("✗ Progress percentage element not found")
            
        else:
            print(f"Failed to get page. Status code: {response.status_code}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_template_rendering()
