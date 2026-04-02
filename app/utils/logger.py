import logging, json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({

            "level":record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            **getattr(record, "__dict__", {})
        })
    
def get_logger(name: str):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger
    