
import logging

logger = logging.getLogger("api")
if not logger.handlers:
    handler = logging.StreamHandler()
    fmt = "%(levelname)s %(asctime)s [%(name)s] %(message)s"
    handler.setFormatter(logging.Formatter(fmt))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)