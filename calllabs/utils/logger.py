import logging
from functools import wraps
from datetime import datetime
import os 
from calllabs.telemetry.logging_filter import TracingContextFilter  # ← add
logger = logging.getLogger("calllabs")
logger.addFilter(TracingContextFilter())                             # ← add


def create_logger():
    path = 'Logs'
    if not os.path.exists(path):
        os.makedirs(path)

    logger = logging.getLogger('execution_logger')
    logger.setLevel(logging.DEBUG)

    fmt = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    formatter = logging.Formatter(fmt)

    # File handler (existing)
    file_name = path + os.sep + datetime.now().strftime('logfile_%Y_%m_%d_%H_%M_%S.log')
    logfile = logging.FileHandler(file_name)
    logfile.setFormatter(formatter)
    logger.addHandler(logfile)

    # Console handler (new) — shows logs in terminal
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)       # ← add this

    return logger

def exception(logger):
	def decorator(func):
		@wraps(func)
		def wrapper(*args, **kwargs):
			logger.info(func.__name__+' started')
			try:
				return func(*args, **kwargs)
			except Exception as e:
				issue = "exception in "+func.__name__+f"due to {e}"+"\n"
				issue = issue+"--------------------------------\n"
				logger.debug(issue)
		return wrapper
	return decorator


logger = create_logger()
