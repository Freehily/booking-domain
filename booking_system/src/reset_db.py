import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

from booking_system import get_logger, models
from booking_system.models.base import DeclarativeBaseModel

logger = get_logger(__name__)

load_dotenv()

host = os.getenv("PG_HOST")
port = os.getenv("PG_PORT")
user = os.getenv("PG_USER")
password = os.getenv("PG_PASSWORD")
database = os.getenv("PG_DATABASE")

DATABASE_URL = f"postgresql://{user}:{password}@{host}:{port}/{database}"

engine = create_engine(DATABASE_URL, connect_args={"sslmode": "require"})

if __name__ == "__main__":
    confirm = (
        input("⚠ This will DROP ALL TABLES in the database. Continue? (y/N): ").strip().lower()
    )
    if confirm == "y":

        confirm = input("...Are you absolutely sure? (y/N): ").strip().lower()

        if confirm == "y":

            print("Dropping all tables...")
            DeclarativeBaseModel.metadata.drop_all(bind=engine)
            print("Creating all tables...")
            DeclarativeBaseModel.metadata.create_all(bind=engine)
            print("✅ Database reset complete.")
        else:
            print("❌ Cancelled.")
    else:
        print("❌ Cancelled.")
