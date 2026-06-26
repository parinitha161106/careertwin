"""RBAC action definitions used across backend and seed data."""

STANDARD_ACTIONS = ("view", "create", "edit", "delete")
APPROVAL_ACTIONS = ("view", "approve", "reject")
RBAC_ACTIONS = ("view", "create", "edit", "delete")

MODULE_ACTIONS = {
    "Dashboard": ("view",),
    "Students": STANDARD_ACTIONS,
    "Resume": STANDARD_ACTIONS,
    "Analytics": STANDARD_ACTIONS,
    "RBAC": RBAC_ACTIONS,
    "AIGuidance": STANDARD_ACTIONS,
    "PlacementScore": STANDARD_ACTIONS,
    "JobRecommendations": STANDARD_ACTIONS,
    "MockInterview": STANDARD_ACTIONS,
}

ROLE_TYPES = (
    ("admin", "Admin"),
    ("custom", "Custom"),
)
