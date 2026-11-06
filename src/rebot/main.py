"""Entrypoint / orchestrator for re-bot-python."""

from __future__ import annotations

import asyncio
import signal
import sys

from rebot.bots.arbitrage import ArbitrageBot
from rebot.config.settings import get_settings
from rebot.utils.logger import get_logger, setup_logging

logger = get_logger("rebot.main")


async def run() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)

    logger.info("=" * 60)
    logger.info("re-bot-python v0.1 — starting")
    logger.info("Network: %s | Dry-run: %s", settings.network, settings.dry_run_mode)
    logger.info("=" * 60)

    if settings.emergency_stop:
        logger.error("EMERGENCY_STOP=true — refusing to start")
        sys.exit(0)

    if settings.dry_run_mode:
        logger.warning("DRY_RUN_MODE is ON — no real transactions will be sent")

    bots = []

    if settings.arbitrage_enabled:
        try:
            bot = ArbitrageBot(settings)
            bots.append(bot)
        except Exception as e:
            logger.error("Failed to initialize ArbitrageBot: %s", e)
            raise

    if not bots:
        logger.error("No bots enabled. Set ARBITRAGE_ENABLED=true (or others later).")
        sys.exit(1)

    # Graceful shutdown
    loop = asyncio.get_running_loop()

    def _shutdown() -> None:
        logger.info("Shutdown signal received")
        for b in bots:
            b.stop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _shutdown)
        except NotImplementedError:
            # Windows
            pass

    tasks = [asyncio.create_task(b.start()) for b in bots]
    await asyncio.gather(*tasks)


def main() -> None:
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.exception("Fatal error: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
