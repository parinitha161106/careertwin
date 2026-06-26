from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .constants import MODULE_ACTIONS
from .decorators import require_permission
from .models import Module, Permission, Role, Student, UserRole
from .permissions import IsAuthenticatedUser
from .rbac import get_user_permissions, has_permission


def _build_module_tree(modules):
    """Build nested module tree with permissions for the permission matrix UI."""
    module_list = list(modules)
    by_id = {m.id: m for m in module_list}

    def get_actions_for_module(module):
        if module.parent_id is None:
            return list(MODULE_ACTIONS.get(module.code, ("view", "create", "edit", "delete")))
        return list(MODULE_ACTIONS.get(module.code, ("view", "create", "edit", "delete")))

    def build_node(module):
        children_modules = [m for m in module_list if m.parent_id == module.id]
        permissions = Permission.objects.filter(module=module).select_related("module")
        perm_map = {p.action: p.id for p in permissions}

        actions = get_actions_for_module(module)
        permission_rows = []
        for action in actions:
            permission_rows.append({
                "action": action,
                "permission_id": perm_map.get(action),
            })

        return {
            "id": module.id,
            "name": module.name,
            "code": module.code,
            "permissions": permission_rows,
            "children": [build_node(child) for child in sorted(children_modules, key=lambda m: (m.order, m.name))],
        }

    roots = [m for m in module_list if m.parent_id is None]
    return [build_node(root) for root in sorted(roots, key=lambda m: (m.order, m.name))]


# =========================================
# STUDENT ENDPOINTS
# =========================================

@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("Students", "create")
def student_register(request):
    data = request.data
    student = Student.objects.create(
        name=data.get("name"),
        email=data.get("email"),
        college=data.get("college"),
        skills=data.get("skills"),
        cgpa=data.get("cgpa"),
    )
    return Response({"message": "Student Registered Successfully", "id": student.id})


@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
@require_permission("Students", "view")
def student_list(request):
    students = Student.objects.all()
    data = [
        {
            "id": s.id,
            "name": s.name,
            "email": s.email,
            "college": s.college,
            "skills": s.skills,
            "cgpa": s.cgpa,
        }
        for s in students
    ]
    return Response(data)


@api_view(["DELETE"])
@permission_classes([IsAuthenticatedUser])
@require_permission("Students", "delete")
def delete_student(request, pk):
    try:
        student = Student.objects.get(id=pk)
    except Student.DoesNotExist:
        return Response({"error": "Student not found"}, status=status.HTTP_404_NOT_FOUND)
    student.delete()
    return Response({"message": "Student Deleted"})


@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
@require_permission("Analytics", "view")
def analytics_data(request):
    return Response({
        "placement_success": 92,
        "resume_score": 80,
        "companies": 150,
    })


# =========================================
# RBAC — ROLES
# =========================================

@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "view")
def list_roles(request):
    roles = Role.objects.all().order_by("name")
    data = []
    for role in roles:
        data.append({
            "id": role.id,
            "name": role.name,
            "role_type": role.role_type,
            "is_system": role.is_system,
            "permission_count": role.permissions.count(),
            "user_count": UserRole.objects.filter(role=role).count(),
        })
    return Response(data)


@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "create")
def create_role(request):
    role_name = request.data.get("name")
    role_type = request.data.get("role_type", "custom")

    if not role_name:
        return Response({"error": "Role name is required"}, status=status.HTTP_400_BAD_REQUEST)

    if Role.objects.filter(name=role_name).exists():
        return Response({"error": "Role already exists"}, status=status.HTTP_400_BAD_REQUEST)

    role = Role.objects.create(name=role_name, role_type=role_type)
    return Response({"message": "Role Created", "role_id": role.id})


@api_view(["PUT"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "edit")
def update_role(request, pk):
    try:
        role = Role.objects.get(id=pk)
    except Role.DoesNotExist:
        return Response({"error": "Role not found"}, status=status.HTTP_404_NOT_FOUND)

    if role.is_system and not request.user.is_superuser:
        return Response({"error": "System roles cannot be modified"}, status=status.HTTP_403_FORBIDDEN)

    name = request.data.get("name")
    role_type = request.data.get("role_type")

    if name:
        role.name = name
    if role_type:
        role.role_type = role_type
    role.save()

    return Response({"message": "Role Updated"})


@api_view(["DELETE"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "delete")
def delete_role(request, pk):
    try:
        role = Role.objects.get(id=pk)
    except Role.DoesNotExist:
        return Response({"error": "Role not found"}, status=status.HTTP_404_NOT_FOUND)

    if role.is_system:
        return Response({"error": "System roles cannot be deleted"}, status=status.HTTP_403_FORBIDDEN)

    role.delete()
    return Response({"message": "Role Deleted"})


@api_view(["GET", "PUT"])
@permission_classes([IsAuthenticatedUser])
def role_permissions(request, pk):
    try:
        role = Role.objects.get(id=pk)
    except Role.DoesNotExist:
        return Response({"error": "Role not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "PUT":
        if not has_permission(request.user, "RBAC", "edit"):
            return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)
        if role.is_system and not request.user.is_superuser:
            return Response({"error": "System role permissions cannot be modified"}, status=status.HTTP_403_FORBIDDEN)

        permission_ids = request.data.get("permission_ids", [])
        permissions = Permission.objects.filter(id__in=permission_ids)

        with transaction.atomic():
            role.permissions.set(permissions)

        return Response({"message": "Permissions Updated", "count": permissions.count()})

    if not has_permission(request.user, "RBAC", "view"):
        return Response({"error": "Permission denied"}, status=status.HTTP_403_FORBIDDEN)

    assigned_ids = set(role.permissions.values_list("id", flat=True))
    modules = Module.objects.all().order_by("order", "name")
    matrix = _build_module_tree(modules)

    def mark_assigned(node):
        for perm in node["permissions"]:
            perm["assigned"] = perm["permission_id"] in assigned_ids if perm["permission_id"] else False
        for child in node["children"]:
            mark_assigned(child)

    for root in matrix:
        mark_assigned(root)

    return Response({
        "role": {"id": role.id, "name": role.name, "role_type": role.role_type},
        "matrix": matrix,
        "assigned_permission_ids": list(assigned_ids),
    })


# =========================================
# RBAC — PERMISSION MATRIX
# =========================================

@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "view")
def permission_matrix(request):
    modules = Module.objects.all().order_by("order", "name")
    return Response(_build_module_tree(modules))


# =========================================
# RBAC — MODULES & PERMISSIONS
# =========================================

@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "create")
def create_module(request):
    name = request.data.get("name")
    code = request.data.get("code")
    parent_id = request.data.get("parent_id")

    if not name or not code:
        return Response({"error": "Name and code are required"}, status=status.HTTP_400_BAD_REQUEST)

    parent = None
    if parent_id:
        try:
            parent = Module.objects.get(id=parent_id)
        except Module.DoesNotExist:
            return Response({"error": "Parent module not found"}, status=status.HTTP_400_BAD_REQUEST)

    module = Module.objects.create(name=name, code=code, parent=parent)
    return Response({"message": "Module Created", "module_id": module.id})


@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "create")
def create_permission(request):
    module_id = request.data.get("module_id")
    action = request.data.get("action")

    try:
        module = Module.objects.get(id=module_id)
    except Module.DoesNotExist:
        return Response({"error": "Module not found"}, status=status.HTTP_404_NOT_FOUND)

    permission, created = Permission.objects.get_or_create(module=module, action=action)
    return Response({
        "message": "Permission Created" if created else "Permission already exists",
        "permission_id": permission.id,
    })


# =========================================
# RBAC — USER ROLE ASSIGNMENT
# =========================================

@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "student")
def list_users(request):
    users = User.objects.all().order_by("username")
    data = []
    for user in users:
        role_ids = list(UserRole.objects.filter(user=user).values_list("role_id", flat=True))
        roles = list(
            UserRole.objects.filter(user=user)
            .select_related("role")
            .values_list("role__name", flat=True)
        )
        data.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_superuser": user.is_superuser,
            "roles": roles,
            "role_ids": role_ids,
        })
    return Response(data)


@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "create")
def create_user(request):
    username = request.data.get("username")
    email = request.data.get("email", "")
    password = request.data.get("password", "changeme123")
    role_ids = request.data.get("role_ids", [])

    if not username:
        return Response({"error": "Username is required"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.create_user(username=username, email=email, password=password)

    for role_id in role_ids:
        try:
            role = Role.objects.get(id=role_id)
            UserRole.objects.get_or_create(user=user, role=role)
        except Role.DoesNotExist:
            continue

    return Response({"message": "User created", "id": user.id}, status=status.HTTP_201_CREATED)


@api_view(["PUT"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "edit")
def update_user(request, pk):
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    username = request.data.get("username")
    email = request.data.get("email")
    password = request.data.get("password")
    role_ids = request.data.get("role_ids")

    if username:
        user.username = username
    if email is not None:
        user.email = email
    if password:
        user.set_password(password)
    user.save()

    if role_ids is not None:
        UserRole.objects.filter(user=user).delete()
        for role_id in role_ids:
            try:
                role = Role.objects.get(id=role_id)
                UserRole.objects.create(user=user, role=role)
            except Role.DoesNotExist:
                continue

    return Response({"message": "User updated"})


@api_view(["DELETE"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "delete")
def delete_user(request, pk):
    try:
        user = User.objects.get(id=pk)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    if user.is_superuser:
        return Response({"error": "Cannot delete super admin"}, status=status.HTTP_403_FORBIDDEN)

    user.delete()
    return Response({"message": "User deleted"})


@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "edit")
def assign_role(request):
    user_id = request.data.get("user_id")
    role_id = request.data.get("role_id")

    try:
        user = User.objects.get(id=user_id)
        role = Role.objects.get(id=role_id)
    except (User.DoesNotExist, Role.DoesNotExist):
        return Response({"error": "User or role not found"}, status=status.HTTP_404_NOT_FOUND)

    UserRole.objects.get_or_create(user=user, role=role)
    return Response({"message": "Role Assigned"})


@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
@require_permission("RBAC", "edit")
def remove_role(request):
    user_id = request.data.get("user_id")
    role_id = request.data.get("role_id")

    deleted, _ = UserRole.objects.filter(user_id=user_id, role_id=role_id).delete()
    if not deleted:
        return Response({"error": "Assignment not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response({"message": "Role Removed"})


# =========================================
# CURRENT USER PERMISSIONS
# =========================================

@api_view(["GET"])
@permission_classes([IsAuthenticatedUser])
def user_permissions(request):
    return Response(get_user_permissions(request.user))
from django.contrib.auth.password_validation import validate_password

# =========================
# CHANGE PASSWORD API
# =========================

@api_view(["POST"])
@permission_classes([IsAuthenticatedUser])
def change_password(request):
    try:
        user = request.user

        if not user or not user.is_authenticated:
            return Response({"error": "Authentication required"}, status=401)

        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not old_password or not new_password:
            return Response({"error": "Both passwords are required"}, status=400)

        if not user.check_password(old_password):
            return Response({"error": "Old password is incorrect"}, status=400)

        user.set_password(new_password)
        user.save()

        return Response({"message": "Password changed successfully"})

    except Exception as e:
        return Response({"error": str(e)}, status=500)