import logging
import os
import sys

class ColourLevelFormatter(logging.Formatter):
    _COLOURS = {
        logging.DEBUG: "\033[2m",           # dim
        logging.INFO: "\033[32m",           # green
        logging.WARNING: "\033[1;33m",      # bold yellow
        logging.ERROR: "\033[1;31m",        # bold red
        logging.CRITICAL: "\033[1;37;41m",  # bold white on red
    }
    _RESET = "\033[0m"


    def format(self, record: logging.LogRecord) -> str:
        original = record.levelname
        colour = self._COLOURS.get(record.levelno, "")
        record.levelname = f"{colour}{original:<8}{self._RESET}"  # pad first, so columns line up
        try:
            return super().format(record)
        finally:
            record.levelname = original   # put it back for any other handlers


def setup_logging(level: int = logging.INFO) -> None:
    fmt = "%(asctime)s %(levelname)s %(message)s" # TODO: once cli.py implemented, can change back to: fmt = "%(asctime)s %(levelname)s %(name)s: %(message)s"

    handler = logging.StreamHandler()
    # isatty(): colour only in a terminal, plain text if output is redirected to a file
    use_colour = sys.stderr.isatty() and "NO_COLOR" not in os.environ
    formatter_cls = ColourLevelFormatter if use_colour else logging.Formatter
    handler.setFormatter(formatter_cls(fmt, datefmt="%H:%M:%S"))

    logging.basicConfig(level=level, handlers=[handler])