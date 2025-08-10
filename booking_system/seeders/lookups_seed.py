from sqlalchemy.orm import Session

from booking_system.models.booking import BookingStatus
from booking_system.models.supplementary.app_roles import AppRole, EmployeeRole

APP_ROLES = [
    ("consumer", "End-customer who books"),
    ("owner", "Business owner"),
    ("employee", "Employee account"),
    ("admin", "Platform admin"),
]

EMPLOYEE_ROLES = [
    ("admin", "Full business permissions"),
    ("manager", "Unit/business manager"),
    ("groomer", "Performs services"),
    ("staff", "Limited staff permissions"),
]

BOOKING_STATUSES = [
    ("hold", "Temporary hold pending payment"),
    ("confirmed", "Confirmed booking"),
    ("cancelled", "Cancelled by user or business"),
    ("no_show", "Customer did not show"),
    ("completed", "Service completed"),
]


def seed_lookups(db: Session) -> None:
    for key, desc in APP_ROLES:
        if not db.get(AppRole, key):
            db.add(AppRole(role_key=key, description=desc))
    for key, desc in EMPLOYEE_ROLES:
        if not db.get(EmployeeRole, key):
            db.add(EmployeeRole(role_key=key, description=desc))
    for key, desc in BOOKING_STATUSES:
        if not db.get(BookingStatus, key):
            db.add(BookingStatus(status_key=key, description=desc))
    db.commit()
    db.commit()
