from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

class CustomUserAdmin(BaseUserAdmin):
    model = User
    list_display = ['username', 'full_name', 'email', 'role', 'is_active', 'is_staff']
    fieldsets = BaseUserAdmin.fieldsets + (
        (None, {'fields': ('full_name', 'role')}),
    )

admin.site.register(User, CustomUserAdmin)

from django.contrib import admin
from .models import ParentChild

@admin.register(ParentChild)
class ParentChildAdmin(admin.ModelAdmin):
    list_display = ('parent', 'child')
    search_fields = ('parent__username', 'child__username')
