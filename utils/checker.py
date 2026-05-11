from eth_utils import to_checksum_address
from loguru import logger
from web3 import AsyncWeb3
from web3.providers import WebSocketProvider

from config import (WSS_URL, INITIAL_AMOUNT, AGGRESSION_FACTOR,
                    MULTICALL_QUOTER_ABI, MULTICALL_ADDRESS, MULTICALL_ABI)
from pools import ALL_POOLS

QUOTERS = {
    "UNI-V3": "0xb27308f9F90D607463bb33eA1BeBb41C27CE5AB6",
    "CAKE-V3": "0xB048Bbc1E65607A9052028D7736391a505b1081E",
    "SUSHI-V3": "0x3Be83D7185906A26f74312DB2a647B7A9c9C378e",
    "RAM-V2": "0xAAAE960F8f69c5e317d6c6662eE2651B630560a8",
}

w3 = AsyncWeb3(WebSocketProvider(
    WSS_URL, websocket_kwargs={"ping_interval": 20, "ping_timeout": 20}
))

quoter = w3.eth.contract(address=to_checksum_address(
    QUOTERS["UNI-V3"]), abi=MULTICALL_QUOTER_ABI
)
multicall = w3.eth.contract(
    address=to_checksum_address(MULTICALL_ADDRESS), abi=MULTICALL_ABI
)


async def verify_and_execute(steps, meta, path_str):
    try:
        calls = []
        amount_list = []
        dec_out_list = []
        amount_in = INITIAL_AMOUNT * AGGRESSION_FACTOR

        for step in steps:
            dex_tag = step["ticker"].split("_")[-1]
            pool_addr = ALL_POOLS[step["ticker"]].lower()
            data = meta[pool_addr]

            if step["t_in"] == data["sym0"]:
                addr_in = to_checksum_address(data["t0_addr"])
                addr_out = to_checksum_address(data["t1_addr"])
                dec_in, dec_out = data["dec0"], data["dec1"]
                exec_price = step["price"]
            else:
                addr_in = to_checksum_address(data["t1_addr"])
                addr_out = to_checksum_address(data["t0_addr"])
                dec_in, dec_out = data["dec1"], data["dec0"]
                exec_price = 1 / step["price"]

            dec_out_list.append(dec_out)

            call_data = quoter.functions.quoteExactInputSingle(
                addr_in, addr_out, data["fee"], int(amount_in * 10**dec_in), 0
            )._encode_transaction_data()

            calls.append((to_checksum_address(QUOTERS[dex_tag]), call_data))

            amount_in *= exec_price
            amount_list.append(amount_in)

        if not w3.provider.is_connected:
            await w3.provider.connect()

        _, data = await multicall.functions.aggregate(calls).call()

        total_multiplier = 1.0
        for i, d in enumerate(data):
            raw_data = []
            raw_out = w3.codec.decode(["uint256"], d)[0]
            raw_data.append(raw_out)
            actual_out = raw_out / 10**dec_out_list[i]
            step_efficiency = actual_out / amount_list[i]
            total_multiplier *= step_efficiency

        profit_pct = (total_multiplier - 1) * 100

        if profit_pct > 0:
            logger.success(f"🔥 ПОДТВЕРЖДЕНО: {profit_pct:.4f}% | {path_str}")
        else:
            logger.warning(f"💨 Минус в блоке: {profit_pct:.4f}% | {path_str}")

    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
