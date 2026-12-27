
from sqlalchemy import inspect, text

from python.api.database import Base, engine, Prediction


MIGRATION_VERSION = "001_user_authentication"


def run_migration():
    inspector = inspect(engine)

    with engine.begin() as connection:

        # Create a migration tracking table if needed.
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version VARCHAR(100) PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))

        # Prevent accidental repeated execution.
        existing = connection.execute(
            text(
                "SELECT version FROM schema_migrations "
                "WHERE version = :version"
            ),
            {"version": MIGRATION_VERSION}
        ).fetchone()

        if existing:
            print("Migration already completed. Nothing was changed.")
            return

        # Remove only prediction history.
        # Other database tables and project files are preserved.
        if "predictions" in inspector.get_table_names():
            connection.execute(
                text("DROP TABLE predictions")
            )
            print("Old prediction history cleared.")

        # Create the updated tables.
        Base.metadata.create_all(bind=connection)

        # Record that this migration has been completed.
        connection.execute(
            text("""
                INSERT INTO schema_migrations (version)
                VALUES (:version)
            """),
            {"version": MIGRATION_VERSION}
        )

    print("Authentication database migration completed.")


if __name__ == "__main__":
    run_migration()
