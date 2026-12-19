import logging
import sqlite3
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)
DB_PATH = "gold/gold.db"


def load_gold(gold_df, db_path=DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS sensor_daily (
            sensor TEXT NOT NULL,
            day TEXT NOT NULL,
            avg_temperature REAL,
            max_pm25 REAL,
            pm25_over_35_hours INTEGER,
            PRIMARY KEY (sensor, day)
        )""")
        for _, row in gold_df.iterrows():
            cur.execute("""INSERT INTO sensor_daily
                (sensor, day, avg_temperature, max_pm25, pm25_over_35_hours)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(sensor, day) DO UPDATE SET
                avg_temperature=excluded.avg_temperature,
                max_pm25=excluded.max_pm25,
                pm25_over_35_hours=excluded.pm25_over_35_hours""",
                (row.sensor, row.day, float(row.avg_temperature), float(row.max_pm25), int(row.pm25_over_35_hours)))
        conn.commit()
        cur.execute("SELECT COUNT(*) FROM sensor_daily")
        count = cur.fetchone()[0]
        logger.info("LOAD_DONE count=%s", count)
        return count
    finally:
        conn.close()


def load_gold_file(day, gold_root="gold", db_path=DB_PATH):
    gold_df = pd.read_parquet(Path(gold_root) / f"{day}.parquet")
    return load_gold(gold_df, db_path)


def get_count(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM sensor_daily")
        return cur.fetchone()[0]
    finally:
        conn.close()
