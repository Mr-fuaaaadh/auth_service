from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, VendorProfile, SocialAccount


# --------------------------
# Inline models
# --------------------------
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'


class VendorProfileInline(admin.StackedInline):
    model = VendorProfile
    can_delete = False
    verbose_name_plural = 'Vendor Profile'
    fk_name = 'user'


class SocialAccountInline(admin.TabularInline):
    model = SocialAccount
    extra = 0
    verbose_name_plural = 'Social Accounts'


# --------------------------
# User admin
# --------------------------
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'email', 'first_name', 'last_name', 'user_type',
        'is_email_verified', 'is_active', 'created_at'
    )
    list_filter = ('user_type', 'is_email_verified', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number', 'date_of_birth', 'profile_picture')}),
        ('Permissions', {'fields': ('user_type', 'is_email_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'user_type', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ('last_login', 'created_at', 'updated_at')
    
    inlines = [UserProfileInline, VendorProfileInline, SocialAccountInline]
    
    def get_inline_instances(self, request, obj=None):
        """Show VendorProfile inline only for vendor users."""
        inlines = [UserProfileInline(self.model, self.admin_site), SocialAccountInline(self.model, self.admin_site)]
        if obj and obj.user_type == 'vendor':
            inlines.insert(1, VendorProfileInline(self.model, self.admin_site))
        return inlines if obj else []


# --------------------------
# VendorProfile admin
# --------------------------
@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'is_approved', 'rating', 'total_products', 'total_sales', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('business_name', 'user__email', 'business_email')
    readonly_fields = ('created_at', 'updated_at', 'approval_date')


# --------------------------
# UserProfile admin
# --------------------------
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'city', 'state', 'country', 'created_at')
    search_fields = ('user__email', 'city', 'state', 'country')
    readonly_fields = ('created_at', 'updated_at')


# --------------------------
# SocialAccount admin
# --------------------------
@admin.register(SocialAccount)
class SocialAccountAdmin(admin.ModelAdmin):
    list_display = ('user', 'provider', 'email', 'created_at')
    list_filter = ('provider', 'created_at')
    search_fields = ('user__email', 'email', 'provider_id')
    readonly_fields = ('created_at', 'updated_at')
