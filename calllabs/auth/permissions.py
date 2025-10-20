from calllabs.auth.config import UserRoles

ROLE_RESPONSIBILITIES = {
    UserRoles.superadmin.value: {
        # Superadmin can do everything
        "can_manage_all": True,
        "description": "Superadmin has unrestricted system control."
    },
    UserRoles.admin.value: {
        # Admin can manage all packages and tests
        "can_create_package": True,
        "can_update_package": True,
        "can_delete_package": True,
        "can_view_package": True,
        "can_create_test": True,
        "can_update_test": True,
        "can_delete_test": True,
        "can_view_test": True,
        "description": "Admin can fully manage tests and packages."
    },
    UserRoles.patient.value: {
        # Patient can only view
        "can_view_package": True,
        "can_view_test": True,
        "description": "Patient can only view tests and packages."
    }
}
