# -*- coding:utf-8 -*-
# @FilePath: /backend/Utils/logger.py
# @Author: Jason
# @Date: 2020-08-17 17:43:53
# @LastEditors: Jason
# @LastEditTime: 2020-12-01 17:16:06
# @Description: .

import os
import logging
import sys
from loguru import logger
from config import IS_DEBUG, LOG_PATH, LOG_FILE_NAME

logging_config = {
    "logger": {
        "path": LOG_PATH,
        "filename": LOG_FILE_NAME,
        "level": "DEBUG" if IS_DEBUG else "INFO",
        "rotation": "1 MB",
        "retention": "1 week",
        "compression": "zip",
        "format": "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    }
}


class InterceptHandler(logging.Handler):
    loglevel_mapping = {
        50: "CRITICAL",  # 危急
        40: "ERROR",
        30: "WARNING",
        20: "INFO",
        10: "DEBUG",
        0: "NOTSET",
    }

    def emit(self, record):
        try:
            level = logger.level(record.levelname).name
        except AttributeError:
            level = self.loglevel_mapping[record.levelno]

        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        log = logger.bind(request_id="app")
        log.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


class Logger:
    @classmethod
    def make_logger(cls):
        _config = logging_config.get("logger")

        _logger = cls.customize_logging(
            os.path.join(_config.get("path"), _config.get("filename")),
            level=_config.get("level"),
            retention=_config.get("retention"),
            rotation=_config.get("rotation"),
            _format=_config.get("format"),
        )
        return _logger

    @classmethod
    def customize_logging(
        cls, filepath: str, level: str, rotation: str, retention: str, _format: str
    ):

        logger.remove()
        logger.add(
            filepath,
            rotation=rotation,
            retention=retention,
            enqueue=True,
            backtrace=True,
            level=level.upper(),
            format=_format,
        )
        logger.add(
            sys.stdout, enqueue=True, backtrace=True, level=level.upper(), format=_format
        )
        logging.basicConfig(handlers=[InterceptHandler()], level=0)
        logging.getLogger("uvicorn.access").handlers = [InterceptHandler()]
        for _log in ["uvicorn", "uvicorn.error", "fastapi"]:
            _logger = logging.getLogger(_log)
            _logger.handlers = [InterceptHandler()]

        return logger.bind(request_id=None, method=None)
