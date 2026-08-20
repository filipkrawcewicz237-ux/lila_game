from sqlalchemy import text
from sqlalchemy.engine import Connection


def add_sqlite_columns(connection: Connection) -> None:
    rows = connection.execute(text("PRAGMA table_info(users)")).fetchall()
    columns = {row[1] for row in rows}
    if "intention_text" not in columns:
        connection.execute(text("ALTER TABLE users ADD COLUMN intention_text TEXT"))
    if "intention_set" not in columns:
        connection.execute(
            text("ALTER TABLE users ADD COLUMN intention_set BOOLEAN NOT NULL DEFAULT 0")
        )
    if "last_free_refill_at" not in columns:
        connection.execute(text("ALTER TABLE users ADD COLUMN last_free_refill_at DATETIME"))
    if "is_blocked" not in columns:
        connection.execute(
            text("ALTER TABLE users ADD COLUMN is_blocked BOOLEAN NOT NULL DEFAULT 0")
        )
    if "last_active_at" not in columns:
        connection.execute(text("ALTER TABLE users ADD COLUMN last_active_at DATETIME"))
