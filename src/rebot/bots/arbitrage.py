"""Dry-run (and future live) arbitrage scanner."""

from __future__ import annotations

import asyncio
from typing import List, Optional, Tuple

from web3 import Web3
from web3.providers.rpc import HTTPProvider

from rebot.config.networks import get_network
from rebot.config.settings import Settings
from rebot.config.tokens import DEFAULT_PAIRS, get_token
from rebot.services.dex import ArbitrageOpportunity, DexService
from rebot.utils.helpers import format_amount, sleep, to_wei
from rebot.utils.logger import get_logger

logger = get_logger("rebot.arbitrage")


class ArbitrageBot:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.network_name = settings.network.lower()
        self.network = get_network(self.network_name)
        self.rpc_url = settings.rpc_url_for(self.network_name)

        self.w3 = Web3(HTTPProvider(self.rpc_url, request_kwargs={"timeout": 30}))
        if not self.w3.is_connected():
            raise ConnectionError(f"Cannot connect to RPC: {self.rpc_url}")

        self.dex = DexService(self.w3, self.network)
        self._running = False

        # Trade sizes in human units (we convert per-token decimals later)
        self.trade_sizes_usd_approx = [50, 200, 500]  # rough notionals for scanning

        logger.info(
            "ArbitrageBot ready | network=%s chain_id=%s dry_run=%s",
            self.network.name,
            self.network.chain_id,
            settings.dry_run_mode,
        )

    def _pairs(self) -> List[Tuple[str, str]]:
        return DEFAULT_PAIRS.get(self.network.chain_id, [])

    async def start(self) -> None:
        self._running = True
        logger.info("ArbitrageBot started (interval=%.1fs)", self.settings.arbitrage_check_interval_sec)

        while self._running:
            if self.settings.emergency_stop:
                logger.error("EMERGENCY_STOP is true — exiting loop")
                break
            try:
                await self.scan_once()
            except Exception as e:
                logger.exception("Scan cycle error: %s", e)
            await sleep(self.settings.arbitrage_check_interval_sec)

    def stop(self) -> None:
        self._running = False
        logger.info("ArbitrageBot stop requested")

    async def scan_once(self) -> List[ArbitrageOpportunity]:
        found: List[ArbitrageOpportunity] = []
        pairs = self._pairs()

        for sym_a, sym_b in pairs:
            token_a = get_token(sym_a, self.network.chain_id)
            token_b = get_token(sym_b, self.network.chain_id)
            if not token_a or not token_b:
                continue

            # Use a few fixed notional sizes in token_a units
            # For stable pairs we approximate $ sizes; for others we use round numbers
            sizes = self._candidate_sizes(token_a.decimals, token_a.symbol)

            for amount_in in sizes:
                try:
                    opp = self.dex.find_arbitrage(
                        amount_in=amount_in,
                        token_a=token_a.address,
                        token_b=token_b.address,
                        token_a_symbol=token_a.symbol,
                        token_b_symbol=token_b.symbol,
                    )
                    if not opp:
                        continue

                    if opp.profit_percent < self.settings.arbitrage_min_profit_percent:
                        continue

                    found.append(opp)
                    self._log_opportunity(opp, token_a.decimals)

                    if not self.settings.dry_run_mode:
                        # Future: call execute path here
                        logger.warning(
                            "LIVE MODE not implemented yet — opportunity logged only"
                        )

                except Exception as e:
                    logger.debug("Pair %s/%s size=%s error: %s", sym_a, sym_b, amount_in, e)

        if not found:
            logger.debug("No opportunities this cycle (%d pairs)", len(pairs))
        return found

    def _candidate_sizes(self, decimals: int, symbol: str) -> List[int]:
        """Return a few amount_in values in raw token units."""
        # Simple heuristic: for stables use ~$ sizes, otherwise fixed amounts
        if symbol in ("USDC", "USDT", "DAI", "USDC.e", "USDCn"):
            human = [50, 200, 500]
        elif symbol in ("WMATIC",):
            human = [100, 500, 2000]
        elif symbol in ("WETH",):
            human = [0.05, 0.2, 0.5]
        else:
            human = [10, 50, 100]

        return [to_wei(h, decimals) for h in human]

    def _log_opportunity(self, opp: ArbitrageOpportunity, decimals: int) -> None:
        profit_human = format_amount(opp.profit_raw, decimals)
        amount_human = format_amount(opp.amount_in, decimals)
        logger.info(
            "[OPPORTUNITY] %s → %s → %s | in=%s %s | profit=%s %s (%.3f%%) | buy=%s sell=%s",
            opp.token_a_symbol,
            opp.token_b_symbol,
            opp.token_a_symbol,
            amount_human,
            opp.token_a_symbol,
            profit_human,
            opp.token_a_symbol,
            opp.profit_percent,
            opp.buy.dex_name,
            opp.sell.dex_name,
        )
