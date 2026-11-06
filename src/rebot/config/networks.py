"""Network and DEX configuration."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class DexConfig:
    name: str
    router: str
    factory: Optional[str] = None
    type: str = "v2"  # "v2" | "v3"
    quoter: Optional[str] = None  # Uniswap V3 QuoterV2


@dataclass(frozen=True)
class NetworkConfig:
    name: str
    chain_id: int
    native_symbol: str
    block_explorer: str
    aave_lending_pool: Optional[str] = None
    weth: Optional[str] = None  # wrapped native
    dexes: List[DexConfig] = field(default_factory=list)


# Addresses are well-known public contract addresses.
# Always verify against official docs / explorers before live use.

NETWORKS: Dict[str, NetworkConfig] = {
    "polygon": NetworkConfig(
        name="Polygon",
        chain_id=137,
        native_symbol="MATIC",
        block_explorer="https://polygonscan.com",
        # Aave V3 Pool on Polygon (more current than V2)
        aave_lending_pool="0x794a61358D6845594F94dc1DB02A252b5b4814aD",
        weth="0x0d500B1d8E8eF31E21C99d1Db9A6444d3ADf1270",  # WMATIC
        dexes=[
            DexConfig(
                name="QuickSwap",
                router="0xa5E0829CaCEd8fFDD4De3c43696c57F7D7A678ff",
                factory="0x5757371414417b8C6CAad45bAeF941aBc7d3Ab32",
                type="v2",
            ),
            DexConfig(
                name="SushiSwap",
                router="0x1b02dA8Cb0d097eB8D57A175b88c7D8b47997506",
                factory="0xc35DADB65012eC5796536bD9864eD8773aBc74C4",
                type="v2",
            ),
            DexConfig(
                name="Uniswap V3",
                router="0xE592427A0AEce92De3Edee1F18E0157C05861564",
                factory="0x1F98431c8aD98523631AE4a59f267346ea31F984",
                type="v3",
                quoter="0x61fFE014bA17989E743c5F6cB21bF9697530B21e",  # QuoterV2
            ),
        ],
    ),
    "optimism": NetworkConfig(
        name="Optimism",
        chain_id=10,
        native_symbol="ETH",
        block_explorer="https://optimistic.etherscan.io",
        aave_lending_pool="0x794a61358D6845594F94dc1DB02A252b5b4814aD",
        weth="0x4200000000000000000000000000000000000006",
        dexes=[
            DexConfig(
                name="Uniswap V3",
                router="0xE592427A0AEce92De3Edee1F18E0157C05861564",
                factory="0x1F98431c8aD98523631AE4a59f267346ea31F984",
                type="v3",
                quoter="0x61fFE014bA17989E743c5F6cB21bF9697530B21e",
            ),
        ],
    ),
    "ethereum": NetworkConfig(
        name="Ethereum",
        chain_id=1,
        native_symbol="ETH",
        block_explorer="https://etherscan.io",
        aave_lending_pool="0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2",  # Aave V3
        weth="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
        dexes=[
            DexConfig(
                name="Uniswap V2",
                router="0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
                factory="0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f",
                type="v2",
            ),
            DexConfig(
                name="SushiSwap",
                router="0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F",
                factory="0xC0AEe478e3658e2610c5F7A4A2E1777cE9e4f2Ac",
                type="v2",
            ),
            DexConfig(
                name="Uniswap V3",
                router="0xE592427A0AEce92De3Edee1F18E0157C05861564",
                factory="0x1F98431c8aD98523631AE4a59f267346ea31F984",
                type="v3",
                quoter="0x61fFE014bA17989E743c5F6cB21bF9697530B21e",
            ),
        ],
    ),
}


def get_network(name: str) -> NetworkConfig:
    key = name.lower()
    if key not in NETWORKS:
        raise KeyError(f"Unknown network: {name}. Available: {list(NETWORKS)}")
    return NETWORKS[key]
