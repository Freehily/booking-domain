import uuid
from datetime import date, time, timedelta

from sqlalchemy.orm import Session

from booking_domain.models.availability import UnitException, UnitWeeklyHours
from booking_domain.models.business.business_unit import BusinessUnit
from booking_domain.models.business.business_unit_room import BusinessUnitRoom


def seed_rooms(db: Session) -> None:
    for unit in db.query(BusinessUnit).all():
        # two rooms per unit if none exist
        existing = db.query(BusinessUnitRoom).filter_by(business_unit_id=unit.id).count()
        if existing == 0:
            db.add_all(
                [
                    BusinessUnitRoom(id=uuid.uuid4(), business_unit_id=unit.id, name="Room A"),
                    BusinessUnitRoom(id=uuid.uuid4(), business_unit_id=unit.id, name="Room B"),
                ]
            )
    db.commit()


def seed_weekly_hours(db: Session) -> None:
    units = db.query(BusinessUnit).all()
    for u in units:
        # Only seed if none exist
        if db.query(UnitWeeklyHours).filter_by(business_unit_id=u.id).first():
            continue
        mon_to_sat = range(0, 6)  # 0=Mon … 5=Sat
        for dow in mon_to_sat:
            db.add(
                UnitWeeklyHours(
                    business_unit_id=u.id,
                    dow=dow,
                    start_local=time(9, 0),
                    end_local=time(17, 0),
                    effective_from=None,
                    effective_to=None,
                )
            )
        # one-off closure next Sunday
        next_sun = date.today() + timedelta(days=(6 - date.today().weekday()) % 7)
        db.add(
            UnitException(
                business_unit_id=u.id,
                starts_at_local=next_sun.replace().strftime("%Y-%m-%d 00:00:00"),  # 00:00
                ends_at_local=next_sun.strftime("%Y-%m-%d 23:59:59"),
                is_closed=True,
            )
        )
    db.commit()
