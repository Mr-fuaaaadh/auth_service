import jwt
from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.mail import send_mail
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.exceptions import TokenError

from users.models import User, UserProfile, VendorProfile
from users.serializers import (
    UserRegistrationSerializer, UserSerializer, ChangePasswordSerializer,
    EmailVerificationSerializer, PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer, UserUpdateSerializer, LoginSerializer,
    TokenSerializer, VendorProfileSerializer, UserProfileSerializer
)
from shared.exceptions import CustomException
from .utils import generate_email_verification_token, verify_email_token


class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            # Authenticate user
            from django.contrib.auth import authenticate
            user = authenticate(request, username=email, password=password)
            
            if not user:
                raise CustomException('Invalid credentials', status.HTTP_401_UNAUTHORIZED)
            
            if not user.is_active:
                raise CustomException('Account is disabled', status.HTTP_401_UNAUTHORIZED)
            
            # Generate tokens
            refresh = RefreshToken.for_user(user)
            
            user_data = UserSerializer(user).data
            
            response_data = {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': user_data,
            }
            
            response = Response(response_data, status=status.HTTP_200_OK)
            
            # Set HTTP-only cookies for enhanced security
            response.set_cookie(
                key='access_token',
                value=str(refresh.access_token),
                httponly=True,
                secure=not settings.DEBUG,
                samesite='Lax',
                max_age=3600  # 1 hour
            )
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,
                secure=not settings.DEBUG,
                samesite='Lax',
                max_age=604800  # 7 days
            )
            
            return response
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class UserRegistrationView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = UserRegistrationSerializer(data=request.data)  # safe here
        try:
            serializer.is_valid(raise_exception=True)
            user = serializer.save()

            # Email verification
            token = generate_email_verification_token(user)
            verification_url = f"{settings.FRONTEND_URL}/verify-email/{token}"
            send_mail(
                subject='Verify Your Email',
                message=f'Click the link to verify your account: {verification_url}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

            # JWT Tokens
            refresh = RefreshToken.for_user(user)
            response_data = {
                "user": UserSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "message": "Registration successful! Verify your email."
            }

            response = Response(response_data, status=status.HTTP_201_CREATED)
            self._set_jwt_cookies(response, refresh)
            return response

        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)

    def get(self, request, *args, **kwargs):
        # Explicitly prevent GET from using request.data
        return Response(
            {"detail": "Method not allowed. Use POST to register."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def _set_jwt_cookies(self, response, refresh):
        response.set_cookie(
            key='access_token',
            value=str(refresh.access_token),
            httponly=True,
            secure=not settings.DEBUG,
            samesite='Lax',
            max_age=3600
        )
        response.set_cookie(
            key='refresh_token',
            value=str(refresh),
            httponly=True,
            secure=not settings.DEBUG,
            samesite='Lax',
            max_age=604800
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token') or request.COOKIES.get('refresh_token')
            
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            response = Response({
                'message': 'Successfully logged out'
            }, status=status.HTTP_200_OK)
            
            # Clear cookies
            response.delete_cookie('access_token')
            response.delete_cookie('refresh_token')
            
            return response
            
        except TokenError:
            raise CustomException('Invalid token', status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class RefreshTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token') or request.COOKIES.get('refresh_token')
            
            if not refresh_token:
                raise CustomException('Refresh token is required', status.HTTP_400_BAD_REQUEST)
            
            token = RefreshToken(refresh_token)
            
            response_data = {
                'access': str(token.access_token),
            }
            
            response = Response(response_data, status=status.HTTP_200_OK)
            
            # Update access token cookie
            response.set_cookie(
                key='access_token',
                value=str(token.access_token),
                httponly=True,
                secure=not settings.DEBUG,
                samesite='Lax',
                max_age=3600
            )
            
            return response
            
        except TokenError:
            raise CustomException('Invalid refresh token', status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
            user = request.user
            
            if not user.check_password(serializer.validated_data['old_password']):
                raise CustomException('Old password is incorrect', status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'message': 'Password changed successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class RequestPasswordResetView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
            email = serializer.validated_data['email']
            
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                # Don't reveal whether email exists
                return Response({
                    'message': 'If the email exists, a password reset link has been sent.'
                }, status=status.HTTP_200_OK)
            
            # Generate password reset token
            token_generator = PasswordResetTokenGenerator()
            token = token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Send email with reset link
            reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}"
            
            send_mail(
                'Password Reset Request',
                f'Click the link to reset your password: {reset_url}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            
            return Response({
                'message': 'If the email exists, a password reset link has been sent.'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class ConfirmPasswordResetView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
            token = serializer.validated_data['token']
            uid = serializer.validated_data['uid']
            
            try:
                user_id = force_str(urlsafe_base64_decode(uid))
                user = User.objects.get(pk=user_id)
            except (TypeError, ValueError, OverflowError, User.DoesNotExist):
                raise CustomException('Invalid reset link', status.HTTP_400_BAD_REQUEST)
            
            token_generator = PasswordResetTokenGenerator()
            if not token_generator.check_token(user, token):
                raise CustomException('Invalid or expired reset token', status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'message': 'Password reset successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
            token = serializer.validated_data['token']
            
            user = verify_email_token(token)
            if not user:
                raise CustomException('Invalid or expired verification token', status.HTTP_400_BAD_REQUEST)
            
            user.is_email_verified = True
            user.save()
            
            return Response({
                'message': 'Email verified successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class ResendVerificationEmailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            user = request.user
            
            if user.is_email_verified:
                raise CustomException('Email is already verified', status.HTTP_400_BAD_REQUEST)
            
            # Generate new verification token
            verification_token = generate_email_verification_token(user)
            
            # Send verification email
            verification_url = f"{settings.FRONTEND_URL}/verify-email/{verification_token}"
            
            send_mail(
                'Verify Your Email Address',
                f'Click the link to verify your email: {verification_url}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            
            return Response({
                'message': 'Verification email sent successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            user_data = UserSerializer(request.user).data
            return Response(user_data, status=status.HTTP_200_OK)
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)

    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        
        try:
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            user_data = UserSerializer(request.user).data
            return Response(user_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class VendorProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not request.user.is_vendor:
            raise CustomException('User is not a vendor', status.HTTP_403_FORBIDDEN)
        
        try:
            vendor_profile = request.user.vendor_profile
            serializer = VendorProfileSerializer(vendor_profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except VendorProfile.DoesNotExist:
            raise CustomException('Vendor profile not found', status.HTTP_404_NOT_FOUND)

    def put(self, request):
        if not request.user.is_vendor:
            raise CustomException('User is not a vendor', status.HTTP_403_FORBIDDEN)
        
        try:
            vendor_profile = request.user.vendor_profile
            serializer = VendorProfileSerializer(
                vendor_profile, 
                data=request.data, 
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except VendorProfile.DoesNotExist:
            raise CustomException('Vendor profile not found', status.HTTP_404_NOT_FOUND)
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            user_profile = request.user.user_profile
            serializer = UserProfileSerializer(user_profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            raise CustomException('User profile not found', status.HTTP_404_NOT_FOUND)

    def put(self, request):
        try:
            user_profile = request.user.user_profile
            serializer = UserProfileSerializer(
                user_profile, 
                data=request.data, 
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            return Response(serializer.data, status=status.HTTP_200_OK)
            
        except UserProfile.DoesNotExist:
            raise CustomException('User profile not found', status.HTTP_404_NOT_FOUND)
        except Exception as e:
            raise CustomException(str(e), status.HTTP_400_BAD_REQUEST)