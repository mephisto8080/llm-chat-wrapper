import logging
import os
import json
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime, timezone
from config import LOG_LEVEL


class LogbackJSONFormatter(logging.Formatter):
    """Logback-style JSON formatter."""

    def format(self, record):
        log_record = {
            "@timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
            "level": record.levelname,
            "thread": record.threadName,
            "logger": record.name,
            "message": record.getMessage(),
            "context": "default",
        }
        if record.exc_info:
            log_record["stack_trace"] = self.formatException(record.exc_info)
        return json.dumps(log_record)

LOG_DIR = "logs"


def setup_logger():
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("api-gateway")
    logger.setLevel(LOG_LEVEL)

    # Logback-style console format
    console_format = logging.Formatter(
        "%(asctime)s.%(msecs)03d [%(threadName)s] %(levelname)-5s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    json_format = LogbackJSONFormatter()

    # Console handler - human readable
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # File handler - JSON format, rotates at midnight, keeps 30 days of logs
    today = datetime.now().strftime("%Y%m%d")
    log_file = os.path.join(LOG_DIR, f"app_log_llm_router_{today}.log")
    file_handler = TimedRotatingFileHandler(
        log_file,
        when="midnight",
        interval=1,
        backupCount=30,
        atTime=None,
    )
    file_handler.suffix = "%Y%m%d"
    file_handler.namer = lambda name: os.path.join(
        LOG_DIR, f"app_log_llm_router_{name.split('.')[-1]}.log"
    )
    file_handler.setFormatter(json_format)
    logger.addHandler(file_handler)

    return logger


logger = setup_logger()
