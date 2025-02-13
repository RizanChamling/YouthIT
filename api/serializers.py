from rest_framework import serializers
from django.contrib.auth.models import User
from course.models import (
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

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')
        read_only_fields = ('id',)

class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ('user', 'has_paid', 'course_completed', 'last_section_accessed')
        read_only_fields = ('has_paid', 'course_completed')

class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ('id', 'text', 'is_correct')
        extra_kwargs = {'is_correct': {'write_only': True}}  # Hide correct answer in API responses

class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ('id', 'text', 'choices')

class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Quiz
        fields = ('id', 'title', 'passing_score', 'is_final', 'questions')

class CourseSectionSerializer(serializers.ModelSerializer):
    quizzes = QuizSerializer(many=True, read_only=True)
    
    class Meta:
        model = CourseSection
        fields = ('id', 'title', 'content', 'order', 'minimum_time_seconds', 'quizzes')

class UserProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProgress
        fields = ('section', 'time_spent', 'completed', 'last_accessed')
        read_only_fields = ('completed',)

class QuizAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizAttempt
        fields = ('quiz', 'score', 'passed', 'completed_at')
        read_only_fields = ('passed', 'completed_at')

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ('amount', 'stripe_payment_id', 'timestamp', 'status', 'metadata')
        read_only_fields = ('stripe_payment_id', 'timestamp', 'status')

class CertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificate
        fields = ('quiz_attempt', 'file_path', 'created_at')
        read_only_fields = ('file_path', 'created_at')

# Registration Serializer
class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'confirm_password', 'first_name', 'last_name')

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError("Passwords do not match")
        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        return user
