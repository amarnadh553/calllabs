from fastapi import Depends
from calllabs.auth import RoleChecker
from calllabs.auth.config import UserRoles


ADMIN = [Depends(RoleChecker(allowed_roles=[UserRoles.admin.value]))]
