import asyncio

from loguru import logger

from config import START_TOKEN
from core import (generate_routes, build_route_map, universal_tracker,
                  analyzer_task)
from utils import update_pool
from utils.checker import w3
from pools import ALL_POOLS


async def main():
    route_data = generate_routes(
        ALL_POOLS,
        start_token=START_TOKEN,
        min_steps=3,
        max_steps=6
    )

    token_sequences = [r[0] for r in route_data]

    logger.info(f"📊 Мониторинг {len(token_sequences)} маршрутов")

    needed_tickers = set()
    for _, tickers in route_data:
        needed_tickers.update(tickers)

    logger.info(f"🔍 Мониторинг {len(needed_tickers)} пар")

    meta = update_pool(needed_tickers, ALL_POOLS)

    prepared_routes, pair_to_routes = build_route_map(route_data)

    await w3.provider.connect()
    logger.info("✅ Соединение для верификации установлено")
    logger.info("📡 Слушаю события блокчейна...")

    await asyncio.gather(
        universal_tracker(meta),
        analyzer_task(
            route_data=route_data,
            meta=meta,
            prepared_routes=prepared_routes,
            pair_to_routes=pair_to_routes,
            )
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.warning("Остановлено пользователем")
    except Exception:
        logger.exception("Критическая ошибка")
