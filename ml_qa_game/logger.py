from __future__ import annotations
import logging
from pathlib import Path

_LOGGER_NAME = "ml_qa_game"
_LOG_FILE_NAME = "game.log"


def get_logger(name: str | None = None) -> logging.Logger:
    logger_name = _LOGGER_NAME if not name else f"{_LOGGER_NAME}.{name}"
    return logging.getLogger(logger_name)


def setup_logging(runtime_dir: Path) -> None:
    base_logger = logging.getLogger(_LOGGER_NAME)
    if base_logger.handlers:
        return

    runtime_dir.mkdir(parents=True, exist_ok=True)
    log_path = runtime_dir / _LOG_FILE_NAME
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    base_logger.setLevel(logging.INFO)
    base_logger.addHandler(file_handler)
    base_logger.addHandler(stream_handler)
    base_logger.propagate = False

    base_logger.info("日志系统初始化完成，日志文件：%s", log_path)
