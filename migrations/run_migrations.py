import os
import psycopg2

table_for_all_migrations = """
    CREATE TABLE IF NOT EXISTS migrations (
        table_id SERIAL PRIMARY KEY,
        table_name TEXT NOT NULL,
        actual_dt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

table_for_last_migration = """
    CREATE TABLE IF NOT EXISTS last_migration (
        table_id SERIAL PRIMARY KEY,
        table_name VARCHAR(50) NOT NULL,
        actual_dt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """


def write_all_migrations(db_url: str):
    with psycopg2.connect(db_url) as conn:
        with conn.cursor() as cursor:
            cursor.execute(table_for_all_migrations)

            cursor.execute("SELECT table_name FROM migrations")
            applied_migrations = {row[0] for row in cursor.fetchall()}
            migrations_dir = os.path.join(os.path.dirname(__file__))
            for file in sorted(os.listdir(path=migrations_dir)):
                if file.endswith(".sql") and file not in applied_migrations:
                    with open(os.path.join(os.path.dirname(__file__), file)) as f:
                        cursor.execute(f.read())
                        cursor.execute(
                            "INSERT INTO migrations (table_name) VALUES (%s);", (file,)
                        )


def write_last_migration(db_url: str):
    with psycopg2.connect(db_url) as conn:
        with conn.cursor() as cursor:
            cursor.execute(table_for_last_migration)

            cursor.execute("SELECT table_name FROM last_migration")
            last_migration = cursor.fetchone()

            applied_migrations = sorted(
                file for file in os.listdir() if file.endswith(".sql")
            )

            if not last_migration:
                for file in applied_migrations:
                    cursor.execute(open(file).read())
                cursor.execute(
                    "INSERT INTO last_migration (table_name) VALUES (%s);",
                    (applied_migrations[-1],),
                )

            else:
                last_applied = last_migration[0]
                new_migrations = applied_migrations[
                    applied_migrations.index(last_applied) + 1 :
                ]

                for file in new_migrations:
                    cursor.execute(open(file).read())

                if new_migrations:
                    cursor.execute(
                        "UPDATE last_migration SET table_name = %s;",
                        (new_migrations[-1],),
                    )
