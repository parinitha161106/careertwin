import logging
import re

from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings

from .rbac import (
    get_user_permissions,
    get_user_modules,
    has_permission,
)

logger = logging.getLogger("careertwin.rbac")


class RBACEnrichmentMiddleware(MiddlewareMixin):

    def process_request(self, request):

        user = getattr(request, "user", None)

        if user and user.is_authenticated:

            request.user_permissions = get_user_permissions(user)
            request.user_modules = get_user_modules(user)

            request.is_admin = user.is_staff
            request.is_superuser = user.is_superuser

            logger.info(
                f"[ACCESS] {user.username} "
                f"{request.method} {request.path}"
            )

        else:

            request.user_permissions = {}
            request.user_modules = []
            request.is_admin = False
            request.is_superuser = False

        return None


class RBACPermissionCheckMiddleware(MiddlewareMixin):

    def __init__(self, get_response):

        self.get_response = get_response

        self.protected_routes = getattr(
            settings,
            "RBAC_PROTECTED_ROUTES",
            {}
        )

        self.route_patterns = []

        for pattern, permission in self.protected_routes.items():

            self.route_patterns.append(
                (
                    re.compile(pattern),
                    permission
                )
            )

    def process_request(self, request):

        user = getattr(request, "user", None)

        for pattern, (module, action) in self.route_patterns:

            if pattern.match(request.path):

                if not user or not user.is_authenticated:

                    return JsonResponse(
                        {
                            "detail": "Authentication Required"
                        },
                        status=401
                    )

                if user.is_superuser:
                    return None

                if (
                    request.method in ["PUT", "PATCH", "DELETE"]
                    and "/admin/" in request.path
                    and not user.is_staff
                ):

                    return JsonResponse(
                        {
                            "detail": (
                                "You cannot modify admin resources."
                            )
                        },
                        status=403
                    )

                allowed = has_permission(
                    user,
                    module,
                    action
                )

                if not allowed:

                    return JsonResponse(
                        {
                            "detail": (
                                f"Permission denied "
                                f"for {module}.{action}"
                            )
                        },
                        status=403
                    )

        return None


class RBACAuditLoggingMiddleware(MiddlewareMixin):

    WRITE_METHODS = ["POST", "PUT", "PATCH", "DELETE"]

    def process_request(self, request):

        if request.method in self.WRITE_METHODS:

            user = getattr(request, "user", None)

            username = (
                user.username
                if user and user.is_authenticated
                else "anonymous"
            )

            logger.info(
                f"[AUDIT REQUEST] "
                f"{username} "
                f"{request.method} "
                f"{request.path}"
            )

        return None

    def process_response(self, request, response):

        if request.method in self.WRITE_METHODS:

            user = getattr(request, "user", None)

            username = (
                user.username
                if user and user.is_authenticated
                else "anonymous"
            )

            logger.info(
                f"[AUDIT RESPONSE] "
                f"{username} "
                f"status={response.status_code}"
            )

        return response