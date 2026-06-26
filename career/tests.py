from django.test import TestCase
from django.contrib.auth.models import User
from .models import Student, Module, Permission, Role, UserRole
from .rbac import has_permission, get_user_roles, get_user_permissions
from django.contrib.auth.models import AnonymousUser
from .rbac import has_any_permission


class StudentModelTest(TestCase):

    def setUp(self):
        self.student = Student.objects.create(
            name="Parinitha",
            email="pari@test.com",
            college="ABC College",
            skills="Python, Django",
            cgpa=8.5
        )

    def test_student_creation(self):
        self.assertEqual(self.student.name, "Parinitha")
        self.assertEqual(self.student.cgpa, 8.5)

    def test_student_str(self):
        self.assertEqual(str(self.student), "Parinitha")


class ModuleModelTest(TestCase):

    def setUp(self):
        self.module = Module.objects.create(
            name="Skills",
            code="SKILLS",
            order=1
        )

    def test_module_creation(self):
        self.assertEqual(self.module.name, "Skills")

    def test_module_str(self):
        self.assertEqual(str(self.module), "Skills")


class PermissionModelTest(TestCase):

    def setUp(self):
        self.module = Module.objects.create(
            name="Projects",
            code="PROJECTS"
        )

        self.permission = Permission.objects.create(
            module=self.module,
            action="view"
        )

    def test_permission_creation(self):
        self.assertEqual(self.permission.action, "view")

    def test_permission_str(self):
        self.assertEqual(
            str(self.permission),
            "PROJECTS - view"
        )


class RoleModelTest(TestCase):

    def setUp(self):
        self.role = Role.objects.create(
            name="Student",
            role_type="custom"
        )

    def test_role_creation(self):
        self.assertEqual(self.role.name, "Student")

    def test_role_str(self):
        self.assertEqual(str(self.role), "Student")


class UserRoleModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="pari",
            password="12345"
        )

        self.role = Role.objects.create(
            name="Admin",
            role_type="custom"
        )

        self.user_role = UserRole.objects.create(
            user=self.user,
            role=self.role
        )

    def test_userrole_creation(self):
        self.assertEqual(
            self.user_role.user.username,
            "pari"
        )

    def test_userrole_str(self):
        self.assertEqual(
            str(self.user_role),
            "pari - Admin"
        )
class RBACFunctionTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="12345"
        )

        self.module = Module.objects.create(
            name="Students",
            code="Students"
        )

        self.permission = Permission.objects.create(
            module=self.module,
            action="view"
        )

        self.role = Role.objects.create(
            name="Viewer",
            role_type="custom"
        )

        self.role.permissions.add(self.permission)

        UserRole.objects.create(
            user=self.user,
            role=self.role
        )

    def test_has_permission_true(self):
        self.assertTrue(
            has_permission(self.user, "Students", "view")
        )

    def test_has_permission_false(self):
        self.assertFalse(
            has_permission(self.user, "Students", "delete")
        )

    def test_get_user_roles(self):
        roles = get_user_roles(self.user)
        self.assertIn("Viewer", roles)

    def test_get_user_permissions(self):
        permissions = get_user_permissions(self.user)
        self.assertEqual(len(permissions), 1)

    def test_user_has_correct_module(self):
        permissions = get_user_permissions(self.user)
        self.assertEqual(
            permissions[0]["module"],
            "Students"
        )

    def test_user_has_correct_action(self):
        permissions = get_user_permissions(self.user)
        self.assertEqual(
            permissions[0]["action"],
            "view"
        )
class AdditionalRBACTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="extrauser",
            password="12345"
        )

        self.module = Module.objects.create(
            name="Students",
            code="Students"
        )

        self.permission = Permission.objects.create(
            module=self.module,
            action="view"
        )

        self.role = Role.objects.create(
            name="ExtraRole",
            role_type="custom"
        )

        self.role.permissions.add(self.permission)

        UserRole.objects.create(
            user=self.user,
            role=self.role
        )

    def test_has_any_permission_true(self):
        self.assertTrue(
            has_any_permission(
                self.user,
                "Students",
                ["view", "delete"]
            )
        )

    def test_has_any_permission_false(self):
        self.assertFalse(
            has_any_permission(
                self.user,
                "Students",
                ["delete", "edit"]
            )
        )

    def test_anonymous_user_permission(self):
        anon = AnonymousUser()
        self.assertFalse(
            has_permission(
                anon,
                "Students",
                "view"
            )
        )

    def test_get_user_roles_count(self):
        roles = get_user_roles(self.user)
        self.assertEqual(len(roles), 1)