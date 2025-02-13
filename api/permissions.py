from rest_framework import permissions

class HasPaidCourse(permissions.BasePermission):
    """
    Custom permission to only allow users who have paid for the course.
    """
    def has_permission(self, request, view):
        # Allow all users to register and authenticate
        if view.__class__.__name__ in ['RegistrationView', 'TokenObtainPairView', 'TokenRefreshView']:
            return True
            
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Allow staff/admin users full access
        if request.user.is_staff:
            return True
            
        # For payment-related views, allow access regardless of payment status
        if view.__class__.__name__ == 'PaymentViewSet':
            return True
            
        # For profile views, allow access
        if view.__class__.__name__ == 'UserProfileViewSet':
            return True
            
        # For all other views, check if user has paid
        try:
            return request.user.userprofile.has_paid
        except:
            return False

    def has_object_permission(self, request, view, obj):
        # Check if user has paid
        try:
            return request.user.userprofile.has_paid
        except:
            return False

class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to access it.
    """
    def has_object_permission(self, request, view, obj):
        # Allow staff/admin users full access
        if request.user.is_staff:
            return True
            
        # Check if the object has a user field
        if hasattr(obj, 'user'):
            return obj.user == request.user
            
        # For UserProfile objects
        if hasattr(obj, 'userprofile'):
            return obj.userprofile.user == request.user
            
        return False

class ReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow read-only access.
    """
    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS
