from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import User, VendorProfile, UserProfile, SocialAccount


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = (
            'email', 'password', 'password2', 'first_name', 'last_name',
            'user_type', 'phone_number', 'date_of_birth'
        )
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
            'user_type': {'required': True}
        }

    def validate(self, attrs):
        """Ensure passwords match and user_type is valid."""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})

        if attrs.get('user_type') not in [User.UserType.CUSTOMER, User.UserType.VENDOR]:
            raise serializers.ValidationError(
                {"user_type": "User type must be either 'customer' or 'vendor'."}
            )

        return attrs

    def create(self, validated_data):
        """Create user and related profiles."""
        # Remove password2 as it's not part of the User model
        validated_data.pop('password2')

        # Create the user
        user = User.objects.create_user(**validated_data)

        # Create associated profiles
        UserProfile.objects.create(user=user)

        if user.is_vendor:
            VendorProfile.objects.create(
                user=user,
                business_name=f"{user.first_name} {user.last_name}'s Business"
            )

        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'
        read_only_fields = ('user',)


class VendorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = VendorProfile
        fields = '__all__'
        read_only_fields = (
            'user', 'is_approved', 'approval_date', 
            'rating', 'total_products', 'total_sales'
        )


class SocialAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialAccount
        fields = ('id', 'provider', 'provider_id', 'email', 'created_at')
        read_only_fields = ('id', 'created_at')


class UserSerializer(serializers.ModelSerializer):
    profile = serializers.SerializerMethodField()
    vendor_profile = serializers.SerializerMethodField()
    social_accounts = SocialAccountSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'user_type', 'phone_number',
            'date_of_birth', 'profile_picture', 'is_email_verified', 'is_active',
            'date_joined', 'last_login', 'created_at', 'updated_at',
            'profile', 'vendor_profile', 'social_accounts'
        )
        read_only_fields = (
            'id', 'date_joined', 'last_login', 'is_email_verified', 
            'created_at', 'updated_at'
        )

    def get_profile(self, obj):
        try:
            profile = obj.user_profile
            return UserProfileSerializer(profile).data
        except UserProfile.DoesNotExist:
            return None

    def get_vendor_profile(self, obj):
        if obj.user_type == User.UserType.VENDOR:
            try:
                vendor_profile = obj.vendor_profile
                return VendorProfileSerializer(vendor_profile).data
            except VendorProfile.DoesNotExist:
                return None
        return None


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'phone_number', 'date_of_birth', 'profile_picture')
        extra_kwargs = {
            'profile_picture': {'required': False}
        }


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True, 
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs


class EmailVerificationSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    uid = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True, 
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )


class TokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()