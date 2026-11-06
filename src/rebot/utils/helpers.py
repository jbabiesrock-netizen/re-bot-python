"""Small helpers."""

import asyncio
from decimal import Decimal
from typing import Union

from web3 import Web3


def to_wei(amount: Union[str, float, Decimal, int], decimals: int = 18) -> int:
    """Convert human amount to integer token units."""
    d = Decimal(str(amount))
    return int(d * (Decimal(10) ** decimals))


def from_wei(amount: int, decimals: int = 18) -> Decimal:
    """Convert integer token units to human Decimal."""
    return Decimal(amount) / (Decimal(10) ** decimals)


def format_amount(amount: int, decimals: int = 18, precision: int = 6) -> str:
    val = from_wei(amount, decimals)
    return f"{val:.{precision}f}"


async def sleep(seconds: float) -> None:
    await asyncio.sleep(seconds)


def checksum(addr: str) -> str:
    return Web3.to_checksum_address(addr)
