import asyncio
import json
import websockets

from loguru import logger

from .state import market_snapshot, update_queue
from config import WSS_URL, TOPIC_SWAP, MIN_PROFIT
from utils.checker import verify_and_execute

Q96 = 2**96


async def universal_tracker(pool_metadata):
    """Один WebSocket на все пулы."""
    while True:
        try:
            async with websockets.connect(WSS_URL) as ws:
                sub_msg = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "eth_subscribe",
                    "params": [
                        "logs", {
                            "address": list(pool_metadata.keys()),
                            "topics": [TOPIC_SWAP]
                        }
                    ]
                }
                await ws.send(json.dumps(sub_msg))
                await ws.recv()

                while True:
                    msg = json.loads(await ws.recv())
                    if "params" in msg:
                        res = msg["params"]["result"]
                        addr = res["address"].lower()
                        data = res["data"].replace("0x", "")

                        p = pool_metadata[addr]
                        sqrtPriceX96 = int(data[128:192], 16)
                        price = ((sqrtPriceX96 / Q96) ** 2) * p["multiplier"]

                        market_snapshot[p["ticker"]] = {
                            "price": price,
                            "profit_factor": p["profit_factor"],
                            "sym0": p["sym0"]
                        }
                        await update_queue.put(p["ticker"])

        except (websockets.ConnectionClosed, Exception) as e:
            logger.error(f"❌ Ошибка связи: {e}. Повтор через 5 секунд...")
            await asyncio.sleep(5)


async def analyzer_task(route_data, meta, prepared_routes, pair_to_routes):
    """Считает только те маршруты, где изменилась цена."""
    while True:
        updated_ticker = await update_queue.get()
        for route_idx in pair_to_routes[updated_ticker]:
            steps = prepared_routes[route_idx]
            tokens, tickers = route_data[route_idx]
            amount = 1.0

            try:
                for step in steps:
                    data = market_snapshot[step["ticker"]]
                    step["price"] = data["price"]

                    if step["t_in"] != data["sym0"]:
                        amount *= (1 / data["price"]) * data["profit_factor"]
                    else:
                        amount *= data["price"] * data["profit_factor"]

                profit = (amount - 1) * 100
                if profit > MIN_PROFIT:
                    path_str = ""
                    for i in range(len(tickers)):
                        path_str += f"{tokens[i]} --({tickers[i]})--> "
                    path_str += tokens[-1]

                    steps_snapshot = [
                        {**step} for step in steps
                    ]
                    asyncio.create_task(
                        verify_and_execute(steps_snapshot, meta, path_str)
                        )

                    logger.success(f"💰 ПРОФИТ {profit:.4f}% | {path_str}")

            except KeyError:
                continue
        update_queue.task_done()
