from .models import UserRole


def _superuser_has_access(user):
    return user.is_authenticated and user.is_superuser


def get_user_permissions(user):
    """Return deduplicated list of {module, action} dicts for a user."""
    if not user.is_authenticated:
        return []

    if _superuser_has_access(user):
        from .models import Permission

        return [
            {"module": p.module.code, "action": p.action}
            for p in Permission.objects.select_related("module").all()
        ]

    seen = set()
    permissions = []

    user_roles = UserRole.objects.filter(user=user).select_related("role")
    for user_role in user_roles:
        for permission in user_role.role.permissions.select_related("module"):
            key = (permission.module.code, permission.action)
            if key not in seen:
                seen.add(key)
                permissions.append({
                    "module": permission.module.code,
                    "action": permission.action,
                })

    return permissions


def get_user_roles(user):
    if not user.is_authenticated:
        return []

    return list(
        UserRole.objects.filter(user=user)
        .select_related("role")
        .values_list("role__name", flat=True)
    )


def has_permission(user, module_code, action_name):
    """Check if user has a specific module + action permission."""
    if not user.is_authenticated:
        return False

    if _superuser_has_access(user):
        return True

    user_roles = UserRole.objects.filter(user=user).select_related("role")

    for user_role in user_roles:
        for permission in user_role.role.permissions.select_related("module"):
            if (
                permission.module.code == module_code
                and permission.action == action_name
            ):
                return True

    return False


def has_any_permission(user, module_code, actions):
    return any(has_permission(user, module_code, action) for action in actions)
def get_user_modules(user):

    permissions = get_user_permissions(user)

    return list(permissions.keys())