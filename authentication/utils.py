from rest_framework import permissions
from django.contrib.auth import get_user_model
User = get_user_model()

class IsAdminUser(permissions.BasePermission):
    """
    Allows access only to admin users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsVendorUser(permissions.BasePermission):
    """
    Allows access only to vendor users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_vendor)


class IsCustomerUser(permissions.BasePermission):
    """
    Allows access only to customer users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_customer)


class IsVendorOrAdmin(permissions.BasePermission):
    """
    Allows access to vendor and admin users.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_vendor or request.user.is_admin)
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Allows access to object owner or admin users.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        
        # Check if obj has user attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'id'):
            return obj.id == request.user.id
        
        return False


class IsEmailVerified(permissions.BasePermission):
    """
    Allows access only to users with verified email.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_email_verified)
    




import jwt
from django.conf import settings
from datetime import datetime, timedelta

def generate_email_verification_token(user):
    """Generate JWT token for email verification."""
    payload = {
        "user_id": user.id,
        "email": user.email,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def verify_email_token(token):
    """Decode token and return the associated User object."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("user_id")

        if not user_id:
            return None
        
        user = User.objects.filter(id=user_id).first()
        return user  # ✅ returns model instance

    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
