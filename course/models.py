from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save
from django.dispatch import receiver
from decimal import Decimal
import os
from django.conf import settings

class CourseSection(models.Model):
    title = models.CharField(max_length=200)
    intro = models.TextField(blank=True)  # Introduction text for the section
    content = models.TextField(blank=True)  # Main content text for the section
    order = models.IntegerField(default=0)
    minimum_time_seconds = models.IntegerField(default=900)  # 15 minutes default
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return self.title

class Quiz(models.Model):
    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
    title = models.CharField(max_length=200)
    passing_score = models.IntegerField(default=75)  # Percentage needed to pass
    is_final = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{'Final Quiz' if self.is_final else 'Section Quiz'}: {self.title}"

class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    
    def __str__(self):
        return self.text

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return self.text

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    has_paid = models.BooleanField(default=False)
    course_completed = models.BooleanField(default=False)
    last_section_accessed = models.ForeignKey(CourseSection, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"Profile: {self.user.username}"

class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    section = models.ForeignKey(CourseSection, on_delete=models.CASCADE)
    time_spent = models.IntegerField(default=0)  # Time spent in seconds
    completed = models.BooleanField(default=False)
    last_accessed = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'section']
    
    def __str__(self):
        return f"{self.user.username} - {self.section.title}"

class QuizAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    score = models.IntegerField()
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - Score: {self.score}"

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    stripe_payment_id = models.CharField(max_length=100, unique=True, null=True, blank=True)  # PaymentIntent ID
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=[
        ('requires_payment_method', 'Requires Payment Method'),
        ('requires_confirmation', 'Requires Confirmation'),
        ('requires_action', 'Requires Action'),
        ('processing', 'Processing'),
        ('succeeded', 'Succeeded'),
        ('canceled', 'Canceled'),
        ('failed', 'Failed')
    ], default='requires_payment_method')
    metadata = models.JSONField(default=dict, blank=True)  # Store additional payment data
    
    def __str__(self):
        return f"{self.user.username} - ${self.amount} - {self.status}"

# Signal to create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()

class Certificate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz_attempt = models.OneToOneField(QuizAttempt, on_delete=models.CASCADE)
    file_path = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Certificate for {self.user.get_full_name()} - {self.created_at.date()}"
    
    def get_absolute_path(self):
        return os.path.join(settings.MEDIA_ROOT, self.file_path)
