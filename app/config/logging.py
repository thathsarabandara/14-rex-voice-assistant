from __future__ import annotations

import logging
import logging.config
import sys

from app.config.settings import settings

_SENSITIVE_KEYS = {
    "password",
    "token",
    "secret",
    "jwt",
    "authorization",
    "api_key",
    "embedding",
}


class _SensitiveFilter(logging.Filter):
    """Strip sensitive fields from log records (best-effort)."""

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: A003
        msg = record.getMessage()
        for key in _SENSITIVE_KEYS:
            if key in msg.lower():
                record.msg = "[REDACTED – sensitive content]"
                record.args = ()
        return True


def setup_logging() -> None:
    level = logging.getLevelName(settings.LOG_LEVEL.upper())

    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(_SensitiveFilter())

    logging.basicConfig(
        level=level,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        handlers=[handler],
    )

    # Suppress noisy third-party loggers
    for noisy in ("httpx", "httpcore", "aiokafka", "speechbrain"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
