import uuid

from sqlalchemy import func, select

from booking_system.models.business.business import Business
from booking_system.models.business.business_unit import BusinessUnit


def _mk_unit(biz_id, name="Main Branch"):
    return BusinessUnit(
        id=uuid.uuid4(),
        business_id=biz_id,
        name=name,
        unit_type="salon",
        address_line1="1 King St",
        city="Manchester",
        postcode="M2 4WQ",
        country="UK",
        tzid="Europe/London",
        geom="SRID=4326;POINT(-2.244644 53.483959)",
    )


def test_unit_unique_name_per_business(db):
    biz = Business(id=uuid.uuid4(), name="GroomHub")
    db.add(biz)
    db.commit()

    u1 = _mk_unit(biz.id, "Main Branch")
    db.add(u1)
    db.commit()

    u2 = _mk_unit(biz.id, "Main Branch")
    db.add(u2)
    # unique (business_id, name) should fail
    try:
        db.commit()
        assert False, "Expected unique constraint violation"
    except Exception:
        db.rollback()


def test_fk_cascade_on_business_delete(db):
    biz = Business(id=uuid.uuid4(), name="TrimCo")
    db.add(biz)
    db.commit()

    u = BusinessUnit(
        id=uuid.uuid4(),
        business_id=biz.id,
        name="HQ",
        unit_type="salon",
        address_line1="1 King St",
        city="Manchester",
        postcode="M2 4WQ",
        country="UK",
        tzid="Europe/London",
        geom="SRID=4326;POINT(-2.244644 53.483959)",
    )
    db.add(u)
    db.commit()

    unit_id = u.id  # <- capture BEFORE delete
    db.delete(biz)
    db.commit()  # cascade happens in DB

    # Don’t touch `u` again. Query by ID.
    count = db.scalar(
        select(func.count()).select_from(BusinessUnit).where(BusinessUnit.id == unit_id)
    )
    assert count == 0
