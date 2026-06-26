from functools import wraps

from rest_framework import status
from rest_framework.response import Response

from .rbac import has_permission


def require_permission(module_code, action):
    """Decorator for function-based API views."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not has_permission(request.user, module_code, action):
                return Response(
                    {"error": "Permission Denied"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
