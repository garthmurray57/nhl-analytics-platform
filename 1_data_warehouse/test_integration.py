"""
test_integration.py — Data Warehouse Integration Smoke Test

Automated end-to-end validation of the ingestion pipeline:
    1. Initialize database schema
    2. Seed player roster from 2 teams
    3. Ingest game logs for 10 sample players
    4. Assert row counts, FK integrity, and data consistency

Manual Shell Command Reference:
    python database_setup.py
    python ingest_roster.py --season 20232024 --teams EDM,TOR
    python ingest_historical.py --player-ids 8478402,8477934,8475786,8476454,8478403,8477956,8480803,8475169,8475789,8479973 --seasons 20232024
"""

import logging
import os
import sqlite3
import sys

from database_setup import DB_PATH, initialize_database
from ingest_roster import ingest_roster
from ingest_historical import ingest_seasons

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

TEST_DB_PATH: str = os.path.join(os.path.dirname(__file__), "test_nhl_data.db")

SAMPLE_TEAMS: list[str] = ["EDM", "TOR"]

SAMPLE_PLAYER_IDS: list[int] = [
    8478402,   # Connor McDavid (EDM)
    8477934,   # Leon Draisaitl (EDM)
    8475786,   # Zach Hyman (EDM)
    8476454,   # Ryan Nugent-Hopkins (EDM)
    8480803,   # Evan Bouchard (EDM)
    8475169,   # Evander Kane (EDM)
    8475789,   # Jack Campbell (EDM)
    8479973,   # Stuart Skinner (EDM)
    8475166,   # John Tavares (TOR)
    8477939,   # William Nylander (TOR)
]

TEST_SEASON: str = "20232024"


def cleanup_test_db() -> None:
    """Remove the test database file if it exists."""
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
        logger.info("Removed existing test database: %s", TEST_DB_PATH)


def count_rows(conn: sqlite3.Connection, table: str) -> int:
    """Return the row count for a given table."""
    cursor = conn.execute(f"SELECT COUNT(*) FROM {table}")
    return cursor.fetchone()[0]


def test_schema_creation() -> None:
    """Verify that both tables exist after initialization."""
    with initialize_database(TEST_DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = [row[0] for row in cursor.fetchall()]

        assert "players" in tables, "Table 'players' missing."
        assert "player_game_logs" in tables, "Table 'player_game_logs' missing."
        logger.info("PASS: Schema creation — tables exist: %s", tables)


def test_roster_ingestion() -> None:
    """Verify that roster ingestion populates the players table."""
    total = ingest_roster(teams=SAMPLE_TEAMS, season=TEST_SEASON, db_path=TEST_DB_PATH)

    assert total > 0, "No players ingested from roster."

    with initialize_database(TEST_DB_PATH) as conn:
        row_count = count_rows(conn, "players")
        assert row_count >= 20, f"Expected >= 20 players, got {row_count}."

        # Verify no NULL names
        cursor = conn.execute(
            "SELECT COUNT(*) FROM players WHERE first_name = '' OR last_name = ''"
        )
        null_names = cursor.fetchone()[0]
        assert null_names == 0, f"Found {null_names} players with empty names."

    logger.info("PASS: Roster ingestion — %d players in table.", row_count)


def test_game_log_ingestion() -> None:
    """Verify that game log ingestion populates player_game_logs with FK integrity."""
    ingest_seasons(
        player_ids=SAMPLE_PLAYER_IDS,
        seasons=[TEST_SEASON],
        db_path=TEST_DB_PATH,
    )

    with initialize_database(TEST_DB_PATH) as conn:
        row_count = count_rows(conn, "player_game_logs")
        assert row_count > 0, "No game log records ingested."

        # FK integrity: every game log player_id must exist in players
        cursor = conn.execute("""
            SELECT COUNT(*) FROM player_game_logs g
            LEFT JOIN players p ON g.player_id = p.id
            WHERE p.id IS NULL
        """)
        orphans = cursor.fetchone()[0]
        assert orphans == 0, f"Found {orphans} orphaned game log records (FK violation)."

        # Verify all 10 players have at least 1 game log
        cursor = conn.execute("""
            SELECT player_id, COUNT(*) as cnt
            FROM player_game_logs
            GROUP BY player_id
        """)
        player_counts = cursor.fetchall()
        assert len(player_counts) == len(SAMPLE_PLAYER_IDS), (
            f"Expected {len(SAMPLE_PLAYER_IDS)} players with game logs, got {len(player_counts)}"
        )

    logger.info("PASS: Game log ingestion — %d records, 0 orphans.", row_count)


def run_all_tests() -> None:
    """Run the full integration test suite."""
    logger.info("=" * 60)
    logger.info("STARTING INTEGRATION SMOKE TEST")
    logger.info("=" * 60)

    cleanup_test_db()

    try:
        test_schema_creation()
        test_roster_ingestion()
        test_game_log_ingestion()
    except AssertionError as exc:
        logger.error("TEST FAILED: %s", exc)
        sys.exit(1)
    except Exception as exc:
        logger.error("UNEXPECTED ERROR: %s", exc)
        sys.exit(1)
    finally:
        if os.path.exists(TEST_DB_PATH):
            os.remove(TEST_DB_PATH)
            logger.info("Cleaned up test database.")

    logger.info("=" * 60)
    logger.info("ALL TESTS PASSED")
    logger.info("=" * 60)


if __name__ == "__main__":
    run_all_tests()
