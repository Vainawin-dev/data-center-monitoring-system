"""Create the SQLite database and tables used by the monitoring system.

Run once before data_logger.py:

    python database_setup.py
"""

import sqlite3

DB_NAME = "log.db"


def setup_database(db_name: str = DB_NAME) -> None:
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS system_logs (
            timestamp      TEXT NOT NULL,
            cpu_percent    REAL,
            memory_percent REAL,
            disk_percent   REAL,
            ping_status    TEXT,
            ping_time      REAL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts_log (
            timestamp       TEXT NOT NULL,
            alert_type      TEXT NOT NULL,
            current_value   REAL,
            threshold_value REAL
        )
        """
    )
    conn.commit()
    conn.close()
    print(f"Database '{db_name}' is ready (tables: system_logs, alerts_log).")


if __name__ == "__main__":
    setup_database()
