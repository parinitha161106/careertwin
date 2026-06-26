from django.db import models
from django.contrib.auth.models import User

from .constants import ROLE_TYPES


# =========================
# STUDENT MODEL
# =========================

class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    college = models.CharField(max_length=200)
    skills = models.CharField(max_length=300)
    cgpa = models.FloatField()

    def __str__(self):
        return self.name


# =========================
# RBAC MODELS
# =========================

class Module(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=100, unique=True, default="")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Permission(models.Model):
    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name="permissions",
    )
    action = models.CharField(max_length=50)

    class Meta:
        unique_together = ("module", "action")

    def __str__(self):
        return f"{self.module.code} - {self.action}"


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    role_type = models.CharField(
        max_length=20,
        choices=ROLE_TYPES,
        default="custom",
    )
    is_system = models.BooleanField(default=False)
    permissions = models.ManyToManyField(Permission, blank=True)

    def __str__(self):
        return self.name


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("user", "role")

    def __str__(self):
        return f"{self.user.username} - {self.role.name}"
