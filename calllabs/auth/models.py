"""
calllabs/auth/models.py
=======================
Role definitions. Add new roles here ONLY — then update permissions.py.
"""

from enum import Enum


class UserRoles(str, Enum):
    superadmin = "superadmin"   # God mode — bypasses all permission checks
    admin      = "admin"        # Lab staff / operations — manages tests, orders
    patient    = "patient"      # End user — books tests, views own data

    @classmethod
    def values(cls) -> list[str]:
        return [r.value for r in cls]

    @classmethod
    def admin_roles(cls) -> list[str]:
        """Roles considered 'staff' (superadmin + admin)."""
        return [cls.superadmin.value, cls.admin.value]

    @classmethod
    def all_roles(cls) -> list[str]:
        return cls.values()