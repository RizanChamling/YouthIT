from django.contrib import admin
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

@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'order', 'minimum_time_seconds', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title', 'content')
    ordering = ('order',)

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'section', 'passing_score', 'is_final')
    list_filter = ('is_final', 'section')
    search_fields = ('title',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'quiz')
    list_filter = ('quiz',)
    search_fields = ('text',)

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct')
    list_filter = ('is_correct', 'question__quiz')
    search_fields = ('text',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'has_paid', 'course_completed')
    list_filter = ('has_paid', 'course_completed')
    search_fields = ('user__username', 'user__email')

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'section', 'time_spent', 'completed', 'last_accessed')
    list_filter = ('completed', 'last_accessed')
    search_fields = ('user__username', 'section__title')

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'passed', 'completed_at')
    list_filter = ('passed', 'completed_at', 'quiz')
    search_fields = ('user__username', 'quiz__title')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'status', 'stripe_payment_id', 'timestamp')
    list_filter = ('status', 'timestamp')
    search_fields = ('user__username', 'stripe_payment_id')
    readonly_fields = ('timestamp',)

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz_attempt', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email', 'file_path')
    readonly_fields = ('created_at',)
