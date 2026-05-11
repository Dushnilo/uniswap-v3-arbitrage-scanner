import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ALCHEMY_API_KEY")

START_TOKEN = os.getenv("START_TOKEN", "USDC")
MIN_PROFIT = float(os.getenv("MIN_PROFIT", 0.1))
INITIAL_AMOUNT = float(os.getenv("INITIAL_AMOUNT", 500))
AGGRESSION_FACTOR = float(os.getenv("AGGRESSION_FACTOR", 1.05))

WSS_URL = f"wss://arb-mainnet.g.alchemy.com/v2/{API_KEY}"
HTTP_URL = f"https://arb-mainnet.g.alchemy.com/v2/{API_KEY}"

TOPIC_SWAP = "0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67"
ERC20_ABI = '[{"inputs":[],"name":"decimals","outputs":[{"internalType":"uint8","name":"","type":"uint8"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"symbol","outputs":[{"internalType":"string","name":"","type":"string"}],"stateMutability":"view","type":"function"}]'
UNISWAP_POOL_ABI = '[{"inputs":[],"name":"token0","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"token1","outputs":[{"internalType":"address","name":"","type":"address"}],"stateMutability":"view","type":"function"},{"inputs":[],"name":"fee","outputs":[{"internalType":"uint24","name":"","type":"uint24"}],"stateMutability":"view","type":"function"}]'

QUOTER_ABI = [
    {
        "inputs": [
            {"internalType": "bytes", "name": "path", "type": "bytes"},
            {"internalType": "uint256", "name": "amountIn", "type": "uint256"}
        ],
        "name": "quoteExactInput",
        "outputs": [
            {"internalType": "uint256", "name": "amountOut", "type": "uint256"},
            {"internalType": "uint160[]",
                "name": "sqrtPriceX96AfterList", "type": "uint160[]"},
            {"internalType": "uint32[]",
                "name": "initializedTicksCrossedList", "type": "uint32[]"},
            {"internalType": "uint256", "name": "gasEstimate", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

MULTICALL_QUOTER_ABI = [{
    "inputs": [
        {"name": "tokenIn", "type": "address"},
        {"name": "tokenOut", "type": "address"},
        {"name": "fee", "type": "uint24"},
        {"name": "amountIn", "type": "uint256"},
        {"name": "sqrtPriceLimitX96", "type": "uint160"}
    ],
    "name": "quoteExactInputSingle",
    "outputs": [{"name": "amountOut", "type": "uint256"}],
    "stateMutability": "view",
    "type": "function"
}]

MULTICALL_ABI = [{
    "inputs": [{
        "components": [
            {
                "internalType": "address",
                "name": "target",
                "type": "address"
            },
            {
                "internalType": "bytes",
                "name": "callData",
                "type": "bytes"
            }
        ],
        "name": "calls",
        "type": "tuple[]"
    }],
    "name": "aggregate",
            "outputs": [
                {
                    "internalType": "uint256",
                    "name": "blockNumber",
                    "type": "uint256"
                },
                {
                    "internalType": "bytes[]",
                    "name": "returnData",
                    "type": "bytes[]"
                }
    ],
    "stateMutability": "payable",
    "type": "function"
}]

MULTICALL_ADDRESS = "0xca11bde05977b3631167028862be2a173976ca11"

if not API_KEY:
    raise ValueError("ALCHEMY_API_KEY не найден! Создай файл .env")
