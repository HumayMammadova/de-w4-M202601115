import json
import logging
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)


def transform_day(day, bronze_root="bronze", silver_root="silver", gold_root="gold"):
    records = []
    for file in sorted((Path(bronze_root) / day).glob("page_*.json")):
        records.extend(json.loads(file.read_text(encoding="utf-8")).get("items", []))
    if not records:
        raise ValueError(f"No records found for {day}")
    df = pd.DataFrame(records)
    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = pd.to_numeric(df["temp_c"])
    df["pm25"] = pd.to_numeric(df["pm25"])
    df["sensor"] = df["sensor"].astype(str)
    df["city"] = df["city"].astype(str)
    Path(silver_root).mkdir(parents=True, exist_ok=True)
    df.to_parquet(Path(silver_root) / f"{day}.parquet", index=False)
    df["day"] = df["ts"].dt.date.astype(str)
    gold = df.groupby(["sensor", "day"], as_index=False).agg(
        avg_temperature=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        pm25_over_35_hours=("pm25", lambda x: int((x > 35).sum())),
    )
    gold["avg_temperature"] = gold["avg_temperature"].round(2)
    Path(gold_root).mkdir(parents=True, exist_ok=True)
    gold.to_parquet(Path(gold_root) / f"{day}.parquet", index=False)
    logger.info("TRANSFORM_DONE date=%s silver_rows=%s gold_rows=%s", day, len(df), len(gold))
    return gold
