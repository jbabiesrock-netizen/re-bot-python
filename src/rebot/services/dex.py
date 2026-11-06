"""DEX quoting and basic arbitrage opportunity detection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Sequence

from web3 import Web3
from web3.contract import Contract

from rebot.config.networks import DexConfig, NetworkConfig
from rebot.utils.helpers import checksum
from rebot.utils.logger import get_logger

logger = get_logger("rebot.dex")

# Minimal ABIs
UNISWAP_V2_ROUTER_ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "amountIn", "type": "uint256"},
            {"internalType": "address[]", "name": "path", "type": "address[]"},
        ],
        "name": "getAmountsOut",
        "outputs": [{"internalType": "uint256[]", "name": "amounts", "type": "uint256[]"}],
        "stateMutability": "view",
        "type": "function",
    }
]

UNISWAP_V3_QUOTER_ABI = [
    {
        "inputs": [
            {
                "components": [
                    {"internalType": "address", "name": "tokenIn", "type": "address"},
                    {"internalType": "address", "name": "tokenOut", "type": "address"},
                    {"internalType": "uint256", "name": "amountIn", "type": "uint256"},
                    {"internalType": "uint24", "name": "fee", "type": "uint24"},
                    {"internalType": "uint160", "name": "sqrtPriceLimitX96", "type": "uint160"},
                ],
                "internalType": "struct IQuoterV2.QuoteExactInputSingleParams",
                "name": "params",
                "type": "tuple",
            }
        ],
        "name": "quoteExactInputSingle",
        "outputs": [
            {"internalType": "uint256", "name": "amountOut", "type": "uint256"},
            {"internalType": "uint160", "name": "sqrtPriceX96After", "type": "uint160"},
            {"internalType": "uint32", "name": "initializedTicksCrossed", "type": "uint32"},
            {"internalType": "uint256", "name": "gasEstimate", "type": "uint256"},
        ],
        "stateMutability": "nonpayable",
        "type": "function",
    }
]

# Common Uniswap V3 fee tiers
V3_FEES = (500, 3000, 10000)  # 0.05%, 0.3%, 1%


@dataclass
class DexQuote:
    dex_name: str
    router: str
    amount_out: int
    path: List[str]
    fee: Optional[int] = None  # V3 only
    dex_type: str = "v2"


@dataclass
class ArbitrageOpportunity:
    token_a_symbol: str
    token_b_symbol: str
    amount_in: int
    buy: DexQuote
    sell: DexQuote
    profit_raw: int  # in token_a units
    profit_percent: float


class DexService:
    def __init__(self, w3: Web3, network: NetworkConfig):
        self.w3 = w3
        self.network = network
        self._v2_contracts: dict[str, Contract] = {}
        self._v3_quoters: dict[str, Contract] = {}

        for dex in network.dexes:
            if dex.type == "v2":
                self._v2_contracts[dex.name] = w3.eth.contract(
                    address=checksum(dex.router), abi=UNISWAP_V2_ROUTER_ABI
                )
            elif dex.type == "v3" and dex.quoter:
                self._v3_quoters[dex.name] = w3.eth.contract(
                    address=checksum(dex.quoter), abi=UNISWAP_V3_QUOTER_ABI
                )

    def _get_v2_quote(
        self, dex: DexConfig, amount_in: int, path: Sequence[str]
    ) -> Optional[DexQuote]:
        try:
            contract = self._v2_contracts.get(dex.name)
            if not contract:
                return None
            path_cs = [checksum(p) for p in path]
            amounts = contract.functions.getAmountsOut(amount_in, path_cs).call()
            amount_out = int(amounts[-1])
            if amount_out <= 0:
                return None
            return DexQuote(
                dex_name=dex.name,
                router=dex.router,
                amount_out=amount_out,
                path=list(path_cs),
                dex_type="v2",
            )
        except Exception as e:
            logger.debug("V2 quote failed %s: %s", dex.name, e)
            return None

    def _get_v3_quote(
        self, dex: DexConfig, amount_in: int, token_in: str, token_out: str
    ) -> Optional[DexQuote]:
        quoter = self._v3_quoters.get(dex.name)
        if not quoter:
            return None

        best: Optional[DexQuote] = None
        token_in_cs = checksum(token_in)
        token_out_cs = checksum(token_out)

        for fee in V3_FEES:
            try:
                # QuoterV2 is nonpayable; use call()
                result = quoter.functions.quoteExactInputSingle(
                    (
                        token_in_cs,
                        token_out_cs,
                        amount_in,
                        fee,
                        0,
                    )
                ).call()
                amount_out = int(result[0])
                if amount_out <= 0:
                    continue
                q = DexQuote(
                    dex_name=f"{dex.name} ({fee / 10000:.2f}%)",
                    router=dex.router,
                    amount_out=amount_out,
                    path=[token_in_cs, token_out_cs],
                    fee=fee,
                    dex_type="v3",
                )
                if best is None or q.amount_out > best.amount_out:
                    best = q
            except Exception as e:
                logger.debug("V3 quote failed %s fee=%s: %s", dex.name, fee, e)
                continue
        return best

    def get_best_quote(
        self, amount_in: int, token_in: str, token_out: str
    ) -> Optional[DexQuote]:
        quotes: List[DexQuote] = []
        for dex in self.network.dexes:
            if dex.type == "v2":
                q = self._get_v2_quote(dex, amount_in, [token_in, token_out])
                if q:
                    quotes.append(q)
            elif dex.type == "v3":
                q = self._get_v3_quote(dex, amount_in, token_in, token_out)
                if q:
                    quotes.append(q)
        if not quotes:
            return None
        return max(quotes, key=lambda x: x.amount_out)

    def find_arbitrage(
        self,
        amount_in: int,
        token_a: str,
        token_b: str,
        token_a_symbol: str = "A",
        token_b_symbol: str = "B",
    ) -> Optional[ArbitrageOpportunity]:
        """
        Simple two-leg arb:
          1. Buy token_b with token_a on one DEX (best price)
          2. Sell token_b back to token_a on a different DEX
        """
        buy_quotes: List[DexQuote] = []
        for dex in self.network.dexes:
            if dex.type == "v2":
                q = self._get_v2_quote(dex, amount_in, [token_a, token_b])
            else:
                q = self._get_v3_quote(dex, amount_in, token_a, token_b)
            if q:
                buy_quotes.append(q)

        if not buy_quotes:
            return None

        best_buy = max(buy_quotes, key=lambda x: x.amount_out)

        sell_quotes: List[DexQuote] = []
        for dex in self.network.dexes:
            # Prefer different venue; still allow same venue for comparison
            if dex.type == "v2":
                q = self._get_v2_quote(dex, best_buy.amount_out, [token_b, token_a])
            else:
                q = self._get_v3_quote(dex, best_buy.amount_out, token_b, token_a)
            if q:
                sell_quotes.append(q)

        if not sell_quotes:
            return None

        best_sell = max(sell_quotes, key=lambda x: x.amount_out)
        profit = best_sell.amount_out - amount_in
        if profit <= 0:
            return None

        profit_pct = (profit / amount_in) * 100.0

        return ArbitrageOpportunity(
            token_a_symbol=token_a_symbol,
            token_b_symbol=token_b_symbol,
            amount_in=amount_in,
            buy=best_buy,
            sell=best_sell,
            profit_raw=profit,
            profit_percent=profit_pct,
        )
