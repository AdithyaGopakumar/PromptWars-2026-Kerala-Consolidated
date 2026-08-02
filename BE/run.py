"""
Application entry point.

Handles:
    - Uncaught exception hook (sys.excepthook)
    - Signal handlers for graceful shutdown (SIGINT, SIGTERM)
    - atexit cleanup
    - Launches uvicorn programmatically

Usage:
    py run.py
"""

import atexit
import logging
import signal
import sys

import uvicorn

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# Exit & exception handlers
# ──────────────────────────────────────────────


def _uncaught_exception_handler(exc_type, exc_value, exc_traceback):
    """Global hook for uncaught exceptions — logs and exits."""
    if issubclass(exc_type, KeyboardInterrupt):
        # Let KeyboardInterrupt pass through normally
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    logger.critical(
        "Uncaught exception",
        exc_info=(exc_type, exc_value, exc_traceback),
    )


def _signal_handler(signum, frame):
    """Handle SIGINT / SIGTERM for graceful shutdown."""
    sig_name = signal.Signals(signum).name
    logger.info("Received %s — initiating graceful shutdown...", sig_name)
    sys.exit(0)


def _atexit_handler():
    """Final cleanup hook — runs on normal interpreter exit."""
    logger.info("Process exiting — cleanup complete")


# ──────────────────────────────────────────────
# Bootstrap
# ──────────────────────────────────────────────


def main() -> None:
    """Configure handlers and launch the server."""

    # Install global exception hook
    sys.excepthook = _uncaught_exception_handler

    # Install signal handlers
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    # Register atexit cleanup
    atexit.register(_atexit_handler)

    # Load settings
    from app.core.config import get_settings
    settings = get_settings()

    # Launch uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.is_development,
        log_level=settings.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    main()
