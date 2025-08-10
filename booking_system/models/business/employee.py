# import random
# from enum import Enum

# from faker import Faker
# from sqlalchemy import Boolean, Column
# from sqlalchemy import Enum as PgEnum
# from sqlalchemy import ForeignKey, Integer
# from sqlalchemy.orm import Session, relationship

# from booking_system import get_logger
# from booking_system.models.base import BaseModel
# from booking_system.models.business.business import Business
# from booking_system.models.business.business_unit import BusinessUnit
# from booking_system.models.user import User

# logger = get_logger(__name__)
# faker = Faker()


# class EmployeeRole(str, Enum):
#     """
#     Defines roles within a business context for an employee.
#     """
#     STAFF = "staff"       # Standard role, limited permissions
#     MANAGER = "manager"   # Elevated permissions for business ops
#     ADMIN = "admin"       # Full permissions across business units
#     GROOMER = "groomer"   # Specialised role for pet grooming


# class Employee(BaseModel):
#     """
#     Represents an employee tied to a business and optionally a specific business unit.

#     Employees are internal users linked to businesses and business units.
#     Permissions are governed by their role, with optional scoping across all units.
#     """
#     __tablename__ = "employee"
#     __table_args__ = {
#         'comment': 'Employees of a business, optionally tied to a specific site (business unit).'
#     }

#     employee_id = Column(
#         Integer,
#         primary_key=True,
#         comment="Unique ID for the employee"
#     )

#     user_id = Column(
#         Integer,
#         ForeignKey("user.user_id"),
#         nullable=False,
#         comment="Foreign key linking to the User table"
#     )

#     business_id = Column(
#         Integer,
#         ForeignKey("business.business_id"),
#         nullable=False,
#         comment="Parent business the employee works for"
#     )

#     business_unit_id = Column(
#         Integer,
#         ForeignKey("business_unit.business_unit_id"),
#         nullable=True,
#         comment="Optional foreign key to a specific business unit (e.g., branch or van)"
#     )

#     role = Column(
#         PgEnum(
#             EmployeeRole,
#             name="employee_role_enum",
#             create_type=True,
#             values_callable=lambda obj: [e.value for e in obj]),
#         nullable=False,
#         default=EmployeeRole.STAFF,
#         comment="Role of the employee defining permission level within the business"
#     )

#     can_view_all_units = Column(
#         Boolean,
#         default=False,
#         comment="If True, employee can access data across all business units"
#     )

#     is_active = Column(
#         Boolean,
#         default=True,
#         comment="Marks whether the employee is currently active in the system"
#     )

#     # Relationships
#     user = relationship("User", back_populates="employees")
#     business = relationship("Business", back_populates="employees")
#     business_unit = relationship("BusinessUnit", back_populates="employees")

#     def __repr__(self):
#         return f"<Employee(id={self.employee_id}, role={self.role}, business_id={self.business_id})>"

#     @classmethod
#     def factory(cls, user_id: int, business_id: int, business_unit_id: int = None) -> "Employee":
#         role = random.choice(list(EmployeeRole))
#         return cls(
#             user_id=user_id,
#             business_id=business_id,
#             business_unit_id=business_unit_id,
#             role=role,
#             can_view_all_units=role in [EmployeeRole.MANAGER, EmployeeRole.ADMIN],
#             is_active=random.randint(1, 10) != 5,
#         )

#     @classmethod
#     def seed(cls, db: Session, count: int = 20):
#         """
#         Seed random employees across businesses and users.

#         Args:
#             db (Session): SQLAlchemy session.
#             count (int): Number of employees to create.
#         """
#         users = db.query(User).all()
#         businesses = db.query(Business).all()
#         business_units = db.query(BusinessUnit).all()

#         if not users or not businesses or not business_units:
#             logger.warning("Missing required users/businesses/units. Seed them first.")
#             return

#         for _ in range(count):
#             user = random.choice(users)
#             business = random.choice(businesses)

#             # Only some employees are tied to specific units
#             unit_candidates = [unit for unit in business_units if unit.business_id == business.business_id]
#             unit = random.choice(unit_candidates) if unit_candidates and random.choice([True, False]) else None

#             employee = cls.factory(
#                 user_id=user.user_id,
#                 business_id=business.business_id,
#                 business_unit_id=unit.business_unit_id if unit else None
#             )
#             db.add(employee)

#         db.commit()
#         logger.info(f"Seeded {count} employees.")
