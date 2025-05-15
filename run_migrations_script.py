import psycopg2
import os

# Database connection string
DB_URL = "postgresql://postgres:postgres@localhost:5432/postgres"
conn = psycopg2.connect(DB_URL)

try:
    # Connect to PostgreSQL
    cursor = conn.cursor()

    # Ensure transactions are enabled
    conn.autocommit = False

    # Create the migrations tracking table if it does not exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id SERIAL PRIMARY KEY,
            filename TEXT UNIQUE NOT NULL,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()

    # Get list of applied migrations
    cursor.execute("SELECT filename FROM migrations;")
    applied_migrations = {row[0] for row in cursor.fetchall()}  # Convert to a set

    # Get list of SQL files sorted alphabetically
    migration_files = sorted(f for f in os.listdir("migrations") if f.endswith(".sql"))

    # Filter out already applied migrations
    new_migrations = [
        file for file in migration_files if file not in applied_migrations
    ]

    if not new_migrations:
        print("No new migrations to apply.")
    else:
        for file in new_migrations:
            file_path = os.path.join("migrations", file)
            print(f"Running migration: {file}")

            with open(file_path, "r") as f:
                sql_script = f.read()

            cursor.execute(sql_script)  # Run the migration
            cursor.execute("INSERT INTO migrations (filename) VALUES (%s);", (file,))
            conn.commit()

        print("All new migrations applied successfully!")

except Exception as e:
    # Rollback transaction if any migration fails
    conn.rollback()
    print(f"Error occurred: {e}")
    print("Rolling back all migrations!")

finally:
    # Close the cursor and connection
    if cursor:
        cursor.close()
    if conn:
        conn.close()
