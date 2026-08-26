import logging
import sys
from config import LOG_LEVEL, LOG_NAME


def get_logger(name: str = LOG_NAME) -> logging.Logger:
    """
    Create and return a singleton logger instance.
    Prevents duplicate handlers during Streamlit reruns.
    """

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)

    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    logger.propagate = False

    return logger
