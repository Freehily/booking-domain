import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

from booking_system.models import Base
from booking_system.models.availabilities import Availabilities  # noqa: F401
from booking_system.models.bookings import Bookings  # noqa: F401
from booking_system.models.businesses import Businesses  # noqa: F401
from booking_system.models.services import Services  # noqa: F401
from booking_system.models.users import Users  # noqa: F401

load_dotenv()

DATABASE_URL = f"postgresql://{os.getenv('PG_USER')}:{os.getenv('PG_PASSWORD')}@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DATABASE')}"

engine = create_engine(DATABASE_URL, connect_args={"sslmode": "require"})

print("Creating tables...")
Base.metadata.create_all(engine)
print("All tables created!")
