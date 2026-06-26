from django.contrib import admin

from .models import Module, Permission, Role, Student, UserRole


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "college", "cgpa")


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "parent", "order")
    list_filter = ("parent",)


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ("module", "action")
    list_filter = ("module", "action")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "role_type", "is_system")
    filter_horizontal = ("permissions",)


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
