from enum import Enum

class UserRoles(str, Enum):
    superadmin = "superadmin"
    admin = "admin"
    patient = "patient"