from enum import StrEnum


class AppRoleKey(StrEnum):
    CONSUMER = "consumer"
    EMPLOYEE = "employee"
    OWNER = "owner"
    ADMIN = "admin"


APP_ROLES = [
    {
        "role_key": AppRoleKey.CONSUMER.value,
        "display_name": "Consumer",
        "description": "End-customer using the app",
    },
    {"role_key": AppRoleKey.OWNER.value, "display_name": "Owner", "description": "Business owner"},
    {
        "role_key": AppRoleKey.EMPLOYEE.value,
        "display_name": "Employee",
        "description": "Staff account",
    },
    {"role_key": AppRoleKey.ADMIN.value, "display_name": "Admin", "description": "Platform admin"},
]


class EmployeeRoleKey(StrEnum):
    STAFF = "staff"
    GROOMER = "groomer"
    MANAGER = "manager"
    ADMIN = "admin"


EMPLOYEE_ROLES = [
    {
        "role_key": EmployeeRoleKey.STAFF.value,
        "display_name": "Staff",
        "description": "Standard staff",
    },
    {
        "role_key": EmployeeRoleKey.GROOMER.value,
        "display_name": "Groomer",
        "description": "Performs grooming",
    },
    {
        "role_key": EmployeeRoleKey.MANAGER.value,
        "display_name": "Manager",
        "description": "Manages a unit",
    },
    {
        "role_key": EmployeeRoleKey.ADMIN.value,
        "display_name": "Admin",
        "description": "Business admin",
    },
]
