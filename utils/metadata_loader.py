import json
import os

from loguru import logger

from utils import get_pool_metadata

FILE_PATH = "pools_data.json"


def update_pool(needed_tickers, all_pools):
    """Проверяет наличие адреса и добавляет, если его нет"""
    found_meta = {}
    missing_tickers = []

    db_data = {}
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            db_data = {k.lower(): v for k, v in raw_data.items()}

    for ticker in needed_tickers:
        addr = all_pools.get(ticker)

        if not addr:
            logger.warning(f"Тикер {ticker} не найден в ALL_POOLS")
            continue

        addr = addr.lower()

        if addr in db_data:
            found_meta[addr] = db_data[addr]
        else:
            missing_tickers.append(ticker)

    if missing_tickers:
        new_meta = get_pool_metadata(missing_tickers)
        found_meta.update(new_meta)
        db_data.update(new_meta)

        with open(FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(db_data, f, ensure_ascii=False, indent=4)

        logger.info(f"✅ Добавлено {len(new_meta)} новых пулов в JSON")

    for p in found_meta.values():
        p["multiplier"] = float(10**p["dec0"] / 10**p["dec1"])

    return found_meta
