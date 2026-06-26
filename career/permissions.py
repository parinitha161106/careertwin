from rest_framework.permissions import BasePermission

from .rbac import has_permission


class IsAuthenticatedUser(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated


class HasModulePermission(BasePermission):
    """
    View must set required_module and required_action attributes.
    Example: view.required_module = "Students"; view.required_action = "view"
    """

    message = "Permission Denied"

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        module = getattr(view, "required_module", None)
        action = getattr(view, "required_action", None)

        if not module or not action:
            return False

        return has_permission(request.user, module, action)


def module_permission(module, action):
    """Factory for function-based views permission check."""

    class _Permission(HasModulePermission):
        def has_permission(self, request, view):
            if not request.user or not request.user.is_authenticated:
                return False
            return has_permission(request.user, module, action)

    return _Permission
