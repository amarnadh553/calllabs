import logging
from functools import wraps
from datetime import datetime
import os 


def create_logger():
    """
    Creates a logger instance with a file handler.
    Returns:
        logging.Logger: A logger instance with a file handler.

    Notes:
        This function creates a logger instance with the name 'execution_logger' and sets its level to DEBUG.
        It also creates a file handler with a filename in the format 'logfile_%Y_%m_%d_%H_%M_%S.log' and adds it to the logger.
        The log file is stored in a directory named 'Logs' in the current working directory.
    """
    path = 'Logs'
    if not os.path.exists(path):
        os.makedirs(path)
    logger = logging.getLogger('execution_logger')
    logger.setLevel(logging.DEBUG)
    
    file_name = path+os.sep+datetime.now().strftime('logfile_%Y_%m_%d_%H_%M_%S.log')
    logfile = logging.FileHandler(file_name)
    fmt = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    formatter = logging.Formatter(fmt)

    logfile.setFormatter(formatter)
    logger.addHandler(logfile)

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
