import json
import logging
import random
import time
from pathlib import Path
import requests

API_URL = "http://localhost:8000/v1/readings"
logger = logging.getLogger(__name__)


def fetch_page(day, page, per_page=20, max_retries=5, base_delay=1.0):
    attempt = 0
    while attempt <= max_retries:
        try:
            response = requests.get(API_URL, params={"date": day, "page": page, "per_page": per_page}, timeout=10)
            logger.info("REQUEST date=%s page=%s status=%s attempt=%s", day, page, response.status_code, attempt + 1)
            if response.status_code == 200:
                return response.json()
            if response.status_code in (429, 503):
                if attempt >= max_retries:
                    response.raise_for_status()
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else base_delay * (2 ** attempt) + random.uniform(0, 0.5)
                logger.warning("RETRY status=%s date=%s page=%s delay=%.2f", response.status_code, day, page, delay)
                time.sleep(delay)
                attempt += 1
                continue
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.warning("REQUEST_ERROR date=%s page=%s error=%s", day, page, exc)
            if attempt >= max_retries:
                raise
            delay = base_delay * (2 ** attempt) + random.uniform(0, 0.5)
            logger.warning("RETRY_EXCEPTION date=%s page=%s delay=%.2f", day, page, delay)
            time.sleep(delay)
            attempt += 1
    raise RuntimeError("Unable to fetch API page")


def extract_day(day, bronze_root="bronze", per_page=20):
    output_dir = Path(bronze_root) / day
    output_dir.mkdir(parents=True, exist_ok=True)
    page = 1
    total = 0
    while True:
        data = fetch_page(day, page, per_page)
        output_file = output_dir / f"page_{page}.json"
        output_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        items = data.get("items", [])
        total += len(items)
        logger.info("BRONZE_SAVED file=%s items=%s", output_file, len(items))
        if len(items) < per_page:
            break
        page += 1
    logger.info("EXTRACT_DONE date=%s pages=%s items=%s", day, page, total)
    return total
