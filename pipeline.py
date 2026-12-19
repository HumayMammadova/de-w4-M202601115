import logging
import sys
from pathlib import Path

from extract import extract_day
from transform import transform_day
from load import load_gold, get_count

LOG_FILE = "logs/pipeline.log"
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s", handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler()])
logger = logging.getLogger("pipeline")


def run(day):
    logger.info("PIPELINE_START date=%s", day)
    extract_day(day)
    gold = transform_day(day)
    before = get_count()
    after = load_gold(gold)
    logger.info("IDEMPOTENCY_COUNT before=%s after=%s", before, after)
    logger.info("PIPELINE_END date=%s", day)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/pipeline.py YYYY-MM-DD")
    run(sys.argv[1])
