from pathlib import Path
from db import DB
from db_config import DB_URL

create_migrations_table_sql = """
    CREATE TABLE IF NOT EXISTS migrations (
        table_id SERIAL PRIMARY KEY,
        table_name TEXT NOT NULL,
        actual_dt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """


def get_sql_files(migr_dir: Path) -> list[Path]:
    sql_files = sorted(file for file in migr_dir.iterdir() if file.suffix == ".sql")
    return sql_files


def get_last_migration(cursor) -> str | None:
    cursor.execute("SELECT table_name FROM migrations ORDER BY table_id desc LIMIT 1;")
    last_migration = cursor.fetchone()
    if not last_migration:
        return None
    return last_migration[0]


def find_new_migrations(sql_files: list[Path], last_applied: str) -> list[Path]:
    if sql_files[-1].name == last_applied:
        return []
    for index, file in enumerate(sql_files):
        if file.name == last_applied:
            new_migrations = sql_files[index + 1 :]
            return new_migrations
    # На случай, если кто-то добавит левую миграцию вручную.
    raise Exception(
        f"Unknown last migration: {last_applied}. Known migrations: {[file.name for file in sql_files]}"
    )


def apply_migrations(cursor, new_migrations: list[Path]):
    for file in new_migrations:
        cursor.execute(file.read_text())
        cursor.execute("INSERT INTO migrations (table_name) VALUES (%s);", (file.name,))
        print(f"Applied {file.name}")


def run_migrations(db_client: DB, migr_dir: Path):
    sql_files = get_sql_files(migr_dir)
    if not sql_files:
        print("No sql files found.")
        return

    with db_client.connection as conn:
        with db_client.connection.cursor() as cursor:
            cursor.execute(create_migrations_table_sql)
            last_applied = get_last_migration(cursor)

            if not last_applied:
                apply_migrations(cursor, sql_files)
            else:
                new_migrations = find_new_migrations(sql_files, last_applied)
                apply_migrations(cursor, new_migrations)

        conn.commit()
    print(f"DB is at {sql_files[-1].name}")


if __name__ == "__main__":
    db_client = DB(DB_URL)
    migr_dir = Path(__file__).parent
    run_migrations(db_client, migr_dir)
