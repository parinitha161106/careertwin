from career.models import *
from django.contrib.auth.models import User


# MODULES

students_module = Module.objects.create(name="Students")
resume_module = Module.objects.create(name="Resume")
analytics_module = Module.objects.create(name="Analytics")


# PERMISSIONS

view_students = Permission.objects.create(
    module=students_module,
    action="view"
)

create_students = Permission.objects.create(
    module=students_module,
    action="create"
)

delete_students = Permission.objects.create(
    module=students_module,
    action="delete"
)


# ROLES

admin_role = Role.objects.create(name="Admin")

viewer_role = Role.objects.create(name="Viewer")


# ASSIGN PERMISSIONS TO ROLES

admin_role.permissions.add(
    view_students,
    create_students,
    delete_students
)

viewer_role.permissions.add(
    view_students
)


# CREATE USER

user = User.objects.create_user(
    username="admin",
    password="admin123"
)


# ASSIGN ROLE

UserRole.objects.create(
    user=user,
    role=admin_role
)

print("RBAC Setup Complete")