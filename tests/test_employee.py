import uuid

import pytest
from sqlalchemy import text as sa_text
from sqlalchemy.exc import IntegrityError

from booking_domain.models.app_user import AppUser
from booking_domain.models.business.employee import Employee


def test_employee_role_fk(db):
    # assume a business & unit exist (from other seeds/tests)
    biz_id = db.execute(sa_text.text("select id from business limit 1")).scalar()
    unit_id = db.execute(
        sa_text.text("select id from business_unit where business_id=:b limit 1"), {"b": biz_id}
    ).scalar()
    u = AppUser(id=uuid.uuid4(), firebase_uid="uid-ok", role_key="employee")
    db.add(u)
    db.commit()

    # valid role_key
    e = Employee(
        id=uuid.uuid4(),
        user_id=u.id,
        business_id=biz_id,
        business_unit_id=unit_id,
        role_key="groomer",
    )
    db.add(e)
    db.commit()

    # invalid role_key -> FK violation
    bad = Employee(
        id=uuid.uuid4(), user_id=u.id, business_id=biz_id, business_unit_id=None, role_key="wizard"
    )
    db.add(bad)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
    db.add(bad)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
    db.rollback()
