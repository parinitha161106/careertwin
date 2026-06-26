from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from career.constants import MODULE_ACTIONS
from career.models import Module, Permission, Role, UserRole


class Command(BaseCommand):
    help = "Seed RBAC modules, permissions, roles, and default admin user"

    def handle(self, *args, **options):
        self.stdout.write("Seeding RBAC data...")

        # Root modules
        career_mgmt = self._upsert_module("Career Management", "CareerManagement", order=1)
        dashboard_mod = self._upsert_module("Dashboard", "Dashboard", parent=career_mgmt, order=0)
        students_mod = self._upsert_module("Students", "Students", parent=career_mgmt, order=1)
        resume_mod = self._upsert_module("Resume Analyzer", "Resume", parent=career_mgmt, order=2)
        analytics_mod = self._upsert_module("Analytics", "Analytics", parent=career_mgmt, order=3)
        ai_mod = self._upsert_module("AI Guidance", "AIGuidance", parent=career_mgmt, order=4)
        placement_mod = self._upsert_module("Placement Score", "PlacementScore", parent=career_mgmt, order=5)
        jobs_mod = self._upsert_module("Job Recommendations", "JobRecommendations", parent=career_mgmt, order=6)
        interview_mod = self._upsert_module("Mock Interview", "MockInterview", parent=career_mgmt, order=7)

        rbac_root = self._upsert_module("Organization", "Organization", order=2)
        rbac_mod = self._upsert_module("Role Management", "RBAC", parent=rbac_root, order=1)

        module_map = {
            "Dashboard": dashboard_mod,
            "Students": students_mod,
            "Resume": resume_mod,
            "Analytics": analytics_mod,
            "AIGuidance": ai_mod,
            "PlacementScore": placement_mod,
            "JobRecommendations": jobs_mod,
            "MockInterview": interview_mod,
            "RBAC": rbac_mod,
        }

        all_permissions = []
        for code, module in module_map.items():
            actions = MODULE_ACTIONS.get(code, ("view", "create", "edit", "delete"))
            for action in actions:
                perm, _ = Permission.objects.get_or_create(module=module, action=action)
                all_permissions.append(perm)

        admin_role, _ = Role.objects.get_or_create(
            name="Admin",
            defaults={"role_type": "admin", "is_system": True},
        )
        admin_role.role_type = "admin"
        admin_role.is_system = True
        admin_role.save()
        admin_role.permissions.set(all_permissions)

        viewer_perms = Permission.objects.filter(
            module__code__in=["Students", "Dashboard"],
            action="view",
        )
        viewer_role, _ = Role.objects.get_or_create(
            name="Viewer",
            defaults={"role_type": "custom", "is_system": False},
        )
        viewer_role.permissions.set(viewer_perms)

        lead_perms = Permission.objects.filter(
            module__code__in=["Students", "Analytics"],
        ).filter(action__in=["view", "create", "edit"])
        lead_role, _ = Role.objects.get_or_create(
            name="Lead",
            defaults={"role_type": "custom", "is_system": False},
        )
        lead_role.permissions.set(lead_perms)

        user, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@careertwin.dev"},
        )
        user.email = "admin@careertwin.dev"
        user.set_password("admin123")
        user.is_superuser = True
        user.is_staff = True
        user.save()
        if created:
            self.stdout.write(
                self.style.SUCCESS("Created superuser: admin / admin123")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("Updated admin credentials: admin / admin123")
            )

        UserRole.objects.get_or_create(user=user, role=admin_role)

        viewer_user, viewer_created = User.objects.get_or_create(
            username="viewer",
            defaults={"email": "viewer@careertwin.dev"},
        )
        if viewer_created:
            viewer_user.set_password("viewer123")
            viewer_user.save()
            self.stdout.write(self.style.SUCCESS("Created viewer user: viewer / viewer123"))

        UserRole.objects.get_or_create(user=viewer_user, role=viewer_role)

        self.stdout.write(self.style.SUCCESS("RBAC seed complete"))

    def _upsert_module(self, name, code, parent=None, order=0):
        module, created = Module.objects.get_or_create(
            code=code,
            defaults={"name": name, "parent": parent, "order": order},
        )
        if not created:
            module.name = name
            module.parent = parent
            module.order = order
            module.save()
        return module
