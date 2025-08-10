import uuid

from faker import Faker
from sqlalchemy.orm import Session

from booking_system.models.app_user import AppUser
from booking_system.models.business.business import Business
from booking_system.models.business.business_unit import BusinessUnit
from booking_system.models.business.business_unit_profile import BusinessUnitProfile
from booking_system.models.business.employee import Employee

faker = Faker()


def get_or_create_user(db: Session, *, role_key: str = "consumer") -> AppUser:
    # assumes AppUser has: id: UUID PK, firebase_uid, role_key, is_active
    u = AppUser(
        id=uuid.uuid4(),
        firebase_uid=str(uuid.uuid4()),
        role_key=role_key,
        is_active=True,
    )
    db.add(u)
    db.flush()
    return u


def seed_unit_profiles(db: Session) -> None:
    units = db.query(BusinessUnit).all()
    for u in units:
        exists = db.query(BusinessUnitProfile).filter_by(business_unit_id=u.id).first()
        if exists:
            continue
        db.add(
            BusinessUnitProfile(
                business_unit_id=u.id,
                profile_photo=None,
                tagline=faker.catch_phrase(),
                bio=faker.paragraph(nb_sentences=3),
                website_url=f"https://{faker.domain_name()}",
                instagram_handle=f"@{faker.user_name()}",
                facebook_handle=f"{faker.user_name()}",
            )
        )
    db.commit()


def seed_employees(db: Session) -> None:
    # For each business: 1 admin (owner), 1 manager, 2 groomers
    for biz in db.query(Business).all():
        # admin at org scope (no unit)
        owner_user = get_or_create_user(db, role_key="owner")
        db.add(
            Employee(
                user_id=owner_user.id,
                business_id=biz.id,
                business_unit_id=None,
                role_key="admin",
                can_view_all_units=True,
            )
        )

        units = db.query(BusinessUnit).filter_by(business_id=biz.id).all()
        if not units:
            continue
        # manager on first unit
        mgr_user = get_or_create_user(db, role_key="employee")
        db.add(
            Employee(
                user_id=mgr_user.id,
                business_id=biz.id,
                business_unit_id=units[0].id,
                role_key="manager",
                can_view_all_units=False,
            )
        )

        # two groomers sprinkled across units
        for i in range(min(2, len(units))):
            gr_user = get_or_create_user(db, role_key="employee")
            db.add(
                Employee(
                    user_id=gr_user.id,
                    business_id=biz.id,
                    business_unit_id=units[i].id,
                    role_key="groomer",
                    can_view_all_units=False,
                )
            )

    db.commit()
    db.commit()
