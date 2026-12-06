
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_DIRECTORY = PROJECT_ROOT / "data"
DATABASE_PATH = DATABASE_DIRECTORY / "bugsyntra.db"


def get_connection(db_path: str | Path = DATABASE_PATH) -> sqlite3.Connection:
    """
    Create a SQLite connection.

    The database directory is created automatically when needed.
    """
    database_path = Path(db_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(database_path), timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")

    return connection


def initialize_database(db_path: str | Path = DATABASE_PATH) -> None:
    """
    Create the repair history table if it does not already exist.
    """
    with get_connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS repair_history (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                original_code TEXT NOT NULL,
                repaired_code TEXT NOT NULL,
                evaluation_result TEXT NOT NULL
            )
            """
        )
