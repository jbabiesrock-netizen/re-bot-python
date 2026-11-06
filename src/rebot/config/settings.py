"""Central configuration loaded from environment / .env."""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Network
    network: str = Field(default="polygon", alias="NETWORK")
    polygon_rpc_url: str = Field(
        default="https://polygon-rpc.com", alias="POLYGON_RPC_URL"
    )
    optimism_rpc_url: Optional[str] = Field(default=None, alias="OPTIMISM_RPC_URL")
    ethereum_rpc_url: Optional[str] = Field(default=None, alias="ETHEREUM_RPC_URL")

    # Wallet
    private_key: Optional[str] = Field(default=None, alias="PRIVATE_KEY")

    # Safety
    dry_run_mode: bool = Field(default=True, alias="DRY_RUN_MODE")
    emergency_stop: bool = Field(default=False, alias="EMERGENCY_STOP")
    enable_safety_checks: bool = Field(default=True, alias="ENABLE_SAFETY_CHECKS")

    # Profit / risk
    min_profit_threshold_usd: float = Field(default=5.0, alias="MIN_PROFIT_THRESHOLD_USD")
    arbitrage_min_profit_percent: float = Field(
        default=0.3, alias="ARBITRAGE_MIN_PROFIT_PERCENT"
    )
    max_trade_size_usd: float = Field(default=500.0, alias="MAX_TRADE_SIZE_USD")
    max_daily_loss_usd: float = Field(default=50.0, alias="MAX_DAILY_LOSS_USD")
    max_gas_price_gwei: float = Field(default=80.0, alias="MAX_GAS_PRICE_GWEI")

    # Bot toggles
    arbitrage_enabled: bool = Field(default=True, alias="ARBITRAGE_ENABLED")
    flashloan_enabled: bool = Field(default=False, alias="FLASHLOAN_ENABLED")
    jit_enabled: bool = Field(default=False, alias="JIT_ENABLED")
    yield_enabled: bool = Field(default=False, alias="YIELD_ENABLED")
    scalper_enabled: bool = Field(default=False, alias="SCALPER_ENABLED")
    sniper_enabled: bool = Field(default=False, alias="SNIPER_ENABLED")
    liquidation_enabled: bool = Field(default=False, alias="LIQUIDATION_ENABLED")

    # Timing / logging
    arbitrage_check_interval_sec: float = Field(
        default=3.0, alias="ARBITRAGE_CHECK_INTERVAL_SEC"
    )
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    def rpc_url_for(self, network: Optional[str] = None) -> str:
        net = (network or self.network).lower()
        if net == "polygon":
            return self.polygon_rpc_url
        if net == "optimism":
            if not self.optimism_rpc_url:
                raise ValueError("OPTIMISM_RPC_URL is not set")
            return self.optimism_rpc_url
        if net == "ethereum":
            if not self.ethereum_rpc_url:
                raise ValueError("ETHEREUM_RPC_URL is not set")
            return self.ethereum_rpc_url
        raise ValueError(f"Unsupported network: {net}")


@lru_cache
def get_settings() -> Settings:
    return Settings()
