import uuid

from sqlalchemy import select

from booking_domain.models.business.business import Business


def test_create_business(db):
    b = Business(id=uuid.uuid4(), name="Paws & Co", email="HELLO@PAWS.CO")
    db.add(b)
    db.commit()
    db.refresh(b)
    assert b.id is not None


def test_citext_case_insensitive(db):
    # Insert upper-case email
    b = Business(id=uuid.uuid4(), name="Case Test", email="HELLO@EXAMPLE.COM")
    db.add(b)
    db.commit()

    # Case-insensitive equality works via CITEXT (server-side)
    found = db.execute(select(Business).where(Business.email == "hello@example.com")).scalar_one()
    assert found.id == b.id
