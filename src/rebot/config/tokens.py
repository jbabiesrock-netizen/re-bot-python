"""Token addresses and metadata per chain."""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class Token:
    symbol: str
    address: str
    decimals: int
    chain_id: int


# chain_id -> symbol -> Token
TOKENS: Dict[int, Dict[str, Token]] = {
    # Polygon
    137: {
        "WMATIC": Token("WMATIC", "0x0d500B1d8E8eF31E21C99d1Db9A6444d3ADf1270", 18, 137),
        "WETH": Token("WETH", "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619", 18, 137),
        "USDC": Token("USDC", "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", 6, 137),  # bridged
        "USDC.e": Token("USDC.e", "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", 6, 137),
        "USDCn": Token("USDCn", "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359", 6, 137),  # native
        "USDT": Token("USDT", "0xc2132D05D31c914a87C6611C10748AEb04B58e8F", 6, 137),
        "DAI": Token("DAI", "0x8f3Cf7ad23Cd3CaDbD9735AFf958023239c6A063", 18, 137),
    },
    # Optimism
    10: {
        "WETH": Token("WETH", "0x4200000000000000000000000000000000000006", 18, 10),
        "USDC": Token("USDC", "0x7F5c764cBc14f9669B88837ca1490cCa17c31607", 6, 10),
        "USDT": Token("USDT", "0x94b008aA00579c1307B0EF2c499aD98a8ce58e58", 6, 10),
        "DAI": Token("DAI", "0xDA10009cBd5D07dd0CeCc66161FC93D7c9000da1", 18, 10),
    },
    # Ethereum
    1: {
        "WETH": Token("WETH", "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", 18, 1),
        "USDC": Token("USDC", "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", 6, 1),
        "USDT": Token("USDT", "0xdAC17F958D2ee523a2206206994597C13D831ec7", 6, 1),
        "DAI": Token("DAI", "0x6B175474E89094C44Da98b954EedeAC495271d0F", 18, 1),
    },
}


def get_token(symbol: str, chain_id: int) -> Optional[Token]:
    return TOKENS.get(chain_id, {}).get(symbol.upper())


def get_token_address(symbol: str, chain_id: int) -> Optional[str]:
    t = get_token(symbol, chain_id)
    return t.address if t else None


# Common pairs we care about for the MVP scanner (symbol pairs)
DEFAULT_PAIRS: Dict[int, list[Tuple[str, str]]] = {
    137: [
        ("WMATIC", "USDC"),
        ("WMATIC", "USDT"),
        ("WETH", "USDC"),
        ("WETH", "WMATIC"),
        ("USDC", "USDT"),
        ("WMATIC", "DAI"),
    ],
    10: [
        ("WETH", "USDC"),
        ("WETH", "USDT"),
        ("USDC", "USDT"),
    ],
    1: [
        ("WETH", "USDC"),
        ("WETH", "USDT"),
        ("USDC", "USDT"),
        ("WETH", "DAI"),
    ],
}
