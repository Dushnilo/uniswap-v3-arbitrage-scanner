from loguru import logger
from web3 import Web3

from config import HTTP_URL, ERC20_ABI, UNISWAP_POOL_ABI
from pools import ALL_POOLS

w3 = Web3(Web3.HTTPProvider(HTTP_URL))


def get_pool_metadata(needed_tickers):
    """Собирает данные только для тех пулов, которые есть в маршрутах."""
    meta = {}
    for ticker in needed_tickers:
        addr = ALL_POOLS.get(ticker)
        if not addr:
            continue

        try:
            checksum_addr = Web3.to_checksum_address(addr)
            pool = w3.eth.contract(address=checksum_addr, abi=UNISWAP_POOL_ABI)

            t0_addr = pool.functions.token0().call()
            t1_addr = pool.functions.token1().call()
            t0 = w3.eth.contract(address=t0_addr, abi=ERC20_ABI)
            t1 = w3.eth.contract(address=t1_addr, abi=ERC20_ABI)
            fee = pool.functions.fee().call()

            meta[addr.lower()] = {
                "ticker": ticker,
                "t0_addr": t0_addr,
                "t1_addr": t1_addr,
                "dec0": t0.functions.decimals().call(),
                "dec1": t1.functions.decimals().call(),
                "sym0": t0.functions.symbol().call(),
                "sym1": t1.functions.symbol().call(),
                "fee": fee,
                "profit_factor": 1 - fee / 1000000
            }

            logger.info(
                f"🚀 Мониторинг пары: {t0.functions.symbol().call()} / "
                f"{t1.functions.symbol().call()} (Комиссия: {fee / 10000}%)"
            )

        except Exception as e:
            logger.error(f"❌ Ошибка загрузки пула {ticker}: {e}")
    return meta
