"""Structured logging with console + optional file output."""

import logging
import sys
from pathlib import Path
from typing import Optional

from rich.logging import RichHandler

_LOGGERS: dict[str, logging.Logger] = {}


def setup_logging(level: str = "INFO", log_dir: Optional[str] = "logs") -> None:
    """Configure root logging once."""
    root = logging.getLogger()
    if root.handlers:
        return  # already configured

    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Rich console
    console = RichHandler(
        rich_tracebacks=True,
        show_path=False,
        markup=True,
    )
    console.setFormatter(logging.Formatter("%(message)s"))
    root.addHandler(console)

    if log_dir:
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(Path(log_dir) / "rebot.log")
        fh.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
            )
        )
        root.addHandler(fh)


def get_logger(name: str = "rebot") -> logging.Logger:
    if name not in _LOGGERS:
        _LOGGERS[name] = logging.getLogger(name)
    return _LOGGERS[name]
