from calllabs.auth.config import UserRoles

ROLE_RESPONSIBILITIES = {
    UserRoles.superadmin.value: {
        # Superadmin can do everything
        "can_manage_all": True,
        "description": "Superadmin has unrestricted system control."
    },
    UserRoles.admin.value: {
        # Admin can manage all categories and tests
        "can_create_category": True,
        "can_update_category": True,
        "can_delete_category": True,
        "can_view_category": True,
        "can_create_test": True,
        "can_update_test": True,
        "can_delete_test": True,
        "can_view_test": True,
        "description": "Admin can fully manage tests and categories."
    },
    UserRoles.patient.value: {
        # Patient can only view
        "can_view_category": True,
        "can_view_test": True,
        "description": "Patient can only view tests and categories."
    }
}
