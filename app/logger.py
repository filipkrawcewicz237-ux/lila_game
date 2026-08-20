import sys
from pathlib import Path

from loguru import logger

LOG_DIR = Path("logs")


def setup_logging() -> None:
    LOG_DIR.mkdir(exist_ok=True)
    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )
    logger.add(
        LOG_DIR / "bot.log",
        rotation="10 MB",
        retention="14 days",
        compression="zip",
        level="DEBUG",
        encoding="utf-8",
    )
