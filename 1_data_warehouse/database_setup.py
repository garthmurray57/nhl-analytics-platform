"""
database_setup.py — NHL Data Warehouse Schema Initialization

Creates the SQLite database and normalized tables for the NHL Analytics Platform.
Idempotent: safe to run multiple times (CREATE TABLE IF NOT EXISTS).

Tables:
    - players: Player biographical and roster data
    - player_game_logs: Per-game statistical records (FK → players)
"""

import contextlib
import logging
import sqlite3
from collections.abc import Generator
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

DB_PATH: str = str(Path(__file__).parent / "nhl_data.db")


def create_tables(conn: sqlite3.Connection) -> None:
    """Create the players and player_game_logs tables with constraints."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id              INTEGER PRIMARY KEY,
            first_name      TEXT NOT NULL,
            last_name       TEXT NOT NULL,
            position        TEXT,
            current_team    TEXT,
            sweater_number  INTEGER,
            shoots_catches  TEXT,
            birth_date      TEXT
        )
    """)
    logger.info("Table 'players' verified.")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS player_game_logs (
            game_id             INTEGER NOT NULL,
            player_id           INTEGER NOT NULL,
            game_date           TEXT NOT NULL,
            team_abbr           TEXT NOT NULL,
            opponent_abbr       TEXT,
            home_road_flag      TEXT,
            goals               INTEGER DEFAULT 0,
            assists             INTEGER DEFAULT 0,
            points              INTEGER DEFAULT 0,
            shots               INTEGER DEFAULT 0,
            pim                 INTEGER DEFAULT 0,
            plus_minus          INTEGER DEFAULT 0,
            time_on_ice         TEXT,
            shifts              INTEGER DEFAULT 0,
            power_play_goals    INTEGER DEFAULT 0,
            power_play_points   INTEGER DEFAULT 0,
            shorthanded_goals   INTEGER DEFAULT 0,
            game_winning_goals  INTEGER DEFAULT 0,
            ot_goals            INTEGER DEFAULT 0,
            PRIMARY KEY (game_id, player_id),
            FOREIGN KEY (player_id) REFERENCES players(id)
        )
    """)
    logger.info("Table 'player_game_logs' verified.")


def create_indexes(conn: sqlite3.Connection) -> None:
    """Create performance indexes on high-frequency lookup columns."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_game_logs_player_id
        ON player_game_logs (player_id)
    """)
    logger.info("Index 'idx_game_logs_player_id' verified.")

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_game_logs_game_date
        ON player_game_logs (game_date)
    """)
    logger.info("Index 'idx_game_logs_game_date' verified.")


@contextlib.contextmanager
def initialize_database(db_path: str = DB_PATH) -> Generator[sqlite3.Connection, None, None]:
    """
    Context manager: initialize the SQLite database with FK enforcement,
    tables, and indexes. Yields an open connection and closes it on exit.
    """
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        logger.info("Connected to database: %s", db_path)
        logger.info("Foreign key enforcement: ON")

        create_tables(conn)
        create_indexes(conn)

        conn.commit()
        logger.info("Database initialization complete.")
        yield conn

    except sqlite3.Error as exc:
        logger.error("Database initialization failed: %s", exc)
        raise

    finally:
        if conn is not None:
            conn.close()
            logger.debug("Database connection closed.")


if __name__ == "__main__":
    with initialize_database() as conn:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        logger.info("Tables in database: %s", tables)
