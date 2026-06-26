from django.urls import path

from . import auth_views, views
from .views import change_password
urlpatterns = [
    # Auth
    path("auth/login/", auth_views.login),
    path("auth/register/", auth_views.register),
    path("auth/logout/", auth_views.logout),
    path("auth/me/", auth_views.me),

    # Students
    path("student/register/", views.student_register),
    path("students/", views.student_list),
    path("student/delete/<int:pk>/", views.delete_student),

    # Analytics
    path("analytics/", views.analytics_data),

    # RBAC — Roles
    path("roles/", views.list_roles),
    path("roles/create/", views.create_role),
    path("roles/<int:pk>/", views.update_role),
    path("roles/<int:pk>/delete/", views.delete_role),
    path("roles/<int:pk>/permissions/", views.role_permissions),
    path("roles/assign/", views.assign_role),
    path("roles/remove/", views.remove_role),

    # RBAC — Matrix & modules
    path("permission-matrix/", views.permission_matrix),
    path("modules/create/", views.create_module),
    path("permissions/create/", views.create_permission),

    # Users
    path("users/", views.list_users),
    path("users/create/", views.create_user),
    path("users/<int:pk>/", views.update_user),
    path("users/<int:pk>/delete/", views.delete_user),

    # Current user
    path("user/permissions/", views.user_permissions),
    path("change-password/", views.change_password),
]
