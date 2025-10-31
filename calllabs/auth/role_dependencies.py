from fastapi import Depends
from calllabs.auth import RoleChecker
from calllabs.auth.config import UserRoles

# Admins (and superadmins) can manage everything
ADMIN_PRIVILEGED = [Depends(RoleChecker(allowed_roles=[UserRoles.admin.value,
                                                       UserRoles.superadmin.value]
                                        ))]

# Patients (view only)
PATIENT_PRIVILEGED = [Depends(RoleChecker(allowed_roles=[UserRoles.patient.value],
                                          required_permission="can_view_category"
                                          ))]

ADMIN_PATIENT_PRIVILEGED = [Depends(RoleChecker(allowed_roles=[UserRoles.admin.value,
                                                               UserRoles.patient.value],
                                          required_permission="can_view_category"
                                          ))]