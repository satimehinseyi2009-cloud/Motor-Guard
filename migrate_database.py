
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import (
    MetaData,
    Table,
    Column,
    String,
    DateTime,
    select,
    insert,
)

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

from python.api.database import Base, engine, Prediction


MIGRATION_NAME = "reset_predictions_for_user_accounts"

metadata = MetaData()

migration_table = Table(
    "schema_migrations",
    metadata,
    Column("name", String(255), primary_key=True),
    Column("applied_at", DateTime, nullable=False),
)


def migrate():

    print("Starting MotorGuard database migration...")

    metadata.create_all(bind=engine, checkfirst=True)

    with engine.begin() as connection:

        completed = connection.execute(
            select(migration_table.c.name).where(
                migration_table.c.name == MIGRATION_NAME
            )
        ).first()

        if completed:
            print("Migration already completed. No changes made.")
            return

        users_table_exists = connection.dialect.has_table(
            connection,
            "users"
        )

        if not users_table_exists:
            raise RuntimeError(
                "Users table does not exist. Migration cancelled."
            )

        print("Removing old prediction history...")

        Prediction.__table__.drop(
            bind=connection,
            checkfirst=True
        )

        print("Creating new user-linked predictions table...")

        Prediction.__table__.create(bind=connection)

        connection.execute(
            insert(migration_table).values(
                name=MIGRATION_NAME,
                applied_at=datetime.utcnow()
            )
        )

    print("Migration completed successfully!")
    print("Old prediction records cleared.")
    print("New prediction table created.")


if __name__ == "__main__":
    migrate()
