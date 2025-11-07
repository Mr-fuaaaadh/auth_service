from django.contrib.auth.backends import ModelBackend
from django.db.models import Q
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
import rest_framework.request as drf_request
from rest_framework.request import Request
from users.models import User


class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            user = User.objects.get(
                Q(email=username) | Q(phone_number=username)
            )
            if user.check_password(password):
                return user
        except User.DoesNotExist:
            return None


class CookieJWTAuthentication(JWTAuthentication):
    """
    Custom JWT authentication that reads token from cookies.
    Safe for non-DRF requests (like Django admin or templates).
    """
    def authenticate(self, request):
        # If request is not DRF Request, skip
        if not isinstance(request, Request):
            return None

        # First try header (default behavior)
        header = self.get_header(request)
        if header is not None:
            return super().authenticate(request)

        # Fallback to cookie
        raw_token = request.COOKIES.get('access_token')
        if raw_token:
            try:
                validated_token = self.get_validated_token(raw_token)
                return self.get_user(validated_token), validated_token
            except (InvalidToken, AuthenticationFailed):
                return None

        return None
