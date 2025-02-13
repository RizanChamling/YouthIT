from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from course.models import (
    CourseSection,
    Quiz,
    Question,
    Choice,
    UserProfile,
    UserProgress,
    Payment
)
from decimal import Decimal

class APITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.profile = UserProfile.objects.get(user=self.user)
        
        # Create test course section
        self.section = CourseSection.objects.create(
            title='Test Section',
            content='Test Content',
            minimum_time_seconds=300
        )
        
        # Create test quiz
        self.quiz = Quiz.objects.create(
            section=self.section,
            title='Test Quiz',
            passing_score=70
        )
        
        # Create test question and choices
        self.question = Question.objects.create(
            quiz=self.quiz,
            text='Test Question'
        )
        self.correct_choice = Choice.objects.create(
            question=self.question,
            text='Correct Answer',
            is_correct=True
        )
        self.wrong_choice = Choice.objects.create(
            question=self.question,
            text='Wrong Answer',
            is_correct=False
        )

    def test_registration(self):
        url = reverse('v1:register')
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'newpass123',
            'confirm_password': 'newpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_token_obtain(self):
        url = reverse('v1:token_obtain_pair')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_course_section_access(self):
        # Test access without payment
        self.client.force_authenticate(user=self.user)
        url = reverse('v1:section-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)  # No access without payment
        
        # Test access with payment
        self.profile.has_paid = True
        self.profile.save()
        
        # Refresh from DB to avoid stale references
        self.profile.refresh_from_db()
        self.user.refresh_from_db()
        
        # Re-authenticate with fresh user object
        self.client.force_authenticate(user=self.user)
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Can access after payment

    def test_quiz_submission(self):
        # First set payment status
        self.profile.has_paid = True
        self.profile.save()
        
        # Refresh from DB to avoid stale references
        self.profile.refresh_from_db()
        self.user.refresh_from_db()
        
        # Then authenticate with fresh user object
        self.client.force_authenticate(user=self.user)
        
        url = reverse('v1:quiz-submit', kwargs={'pk': self.quiz.id})
        data = {
            'answers': {
                str(self.question.id): self.correct_choice.id
            }
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['score'], 100.0)
        self.assertTrue(response.data['passed'])

    def test_progress_tracking(self):
        # First set payment status
        self.profile.has_paid = True
        self.profile.save()
        
        # Refresh from DB to avoid stale references
        self.profile.refresh_from_db()
        self.user.refresh_from_db()
        
        # Then authenticate with fresh user object
        self.client.force_authenticate(user=self.user)
        
        url = reverse('v1:progress-update-time')
        data = {
            'section_id': self.section.id,
            'time': 60
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['time_spent'], 60)
        self.assertFalse(response.data['completed'])  # Not completed yet
        
        # Add more time to complete
        data['time'] = 240  # Total will be 300 seconds (minimum required)
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['time_spent'], 300)
        self.assertTrue(response.data['completed'])

    def test_payment_flow(self):
        self.client.force_authenticate(user=self.user)
        
        # Create payment intent
        url = reverse('v1:payment-create-intent')
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('client_secret', response.data)
        self.assertIn('payment_id', response.data)
        
        # Get payment
        payment = Payment.objects.get(id=response.data['payment_id'])
        self.assertEqual(payment.amount, Decimal('199.00'))  # Default course price
        self.assertEqual(payment.user, self.user)

    def test_unauthorized_access(self):
        # Test access without authentication
        url = reverse('v1:section-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
