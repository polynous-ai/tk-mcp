import logging
from datetime import datetime, timedelta, timezone


class TKMcpLogFormatter(logging.Formatter):
    RED = "\033[0;31m"
    GREEN = "\033[0;32m"
    LIGHT_GRAY = "\033[0;37m"
    LIGHT_GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    BOLD_RED = "\033[1;31m"
    END = "\x1b[0m"

    LOGGING_COLOR = {
        logging.DEBUG: LIGHT_GREEN,
        logging.INFO: LIGHT_GRAY,
        logging.WARNING: YELLOW,
        logging.ERROR: RED,
        logging.CRITICAL: BOLD_RED,
    }

    def __init__(self, fmt: str, enable_color: bool):
        self._enable_color = enable_color
        super().__init__(fmt=fmt)

    def format(self, record):  # type: ignore
        record.levelname = record.levelname[0]
        formatted_message = super(TKMcpLogFormatter, self).format(record)

        return self._build_log_msg(record.levelno, formatted_message)

    def _build_log_msg(self, levelno: int, msg: str) -> str:
        if not self._enable_color:
            return msg

        color = self.LOGGING_COLOR.get(levelno, self.LIGHT_GRAY)
        return f"{color}{msg}{self.END}"

    def formatTime(self, record, datefmt=None):  # type: ignore
        created_time = datetime.fromtimestamp(
            record.created, tz=timezone(timedelta(hours=+9), "JST")
        )
        fmt = datefmt if datefmt is not None else "%Y-%m-%d %H:%M:%S.%03d"

        return created_time.strftime(fmt)


def setup_logging(level: int = logging.WARN, enable_color: bool = True):
    logger = logging.getLogger("tk_mcp")
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        TKMcpLogFormatter(
            fmt="%(asctime)s %(module)s [%(levelname)s] %(message)s",
            enable_color=enable_color,
        )
    )
    logger.addHandler(console_handler)
    logger.setLevel(level)


if __name__ == "__main__":
    setup_logging(logging.DEBUG)
    logger = logging.getLogger("tk_mcp")
    logger.debug("debug")
    logger.info("info")
    logger.warning("warning")
    logger.error("error")
    logger.critical("critical")
