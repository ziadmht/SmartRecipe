from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, AdminAction

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_premium', 'is_admin', 'is_chef', 'is_staff', 'date_joined')
    list_filter = ('is_premium', 'is_admin', 'is_chef', 'is_staff', 'is_superuser', 'is_active', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('avatar', 'bio', 'date_of_birth', 'is_premium', 'is_admin', 'is_chef', 'is_verified', 'premium_until', 'regimes')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('avatar', 'bio', 'date_of_birth', 'is_premium', 'is_admin', 'is_chef', 'is_verified', 'premium_until')
        }),
    )
    filter_horizontal = ('regimes',)

@admin.register(AdminAction)
class AdminActionAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action_type', 'target_user', 'target_recipe', 'timestamp')
    list_filter = ('action_type', 'timestamp', 'admin')
    search_fields = ('admin__username', 'target_user__username', 'target_recipe__titre', 'description')
    readonly_fields = ('admin', 'action_type', 'target_user', 'target_recipe', 'description', 'timestamp')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
