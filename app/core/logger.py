import sys
from loguru import logger

# Remove default handler
logger.remove()

# Console handler — human-readable
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> — <level>{message}</level>",
    level="DEBUG",
    colorize=True,
)

# File handler — structured JSON for monitoring tools
logger.add(
    "logs/app.log",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} — {message}",
    level="INFO",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
)

# Separate error log
logger.add(
    "logs/errors.log",
    level="ERROR",
    rotation="5 MB",
    retention="60 days",
)

__all__ = ["logger"]
