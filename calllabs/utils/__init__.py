import random
from functools import wraps
from calllabs.config.constants import DEV,SUCCESS,FAILED,DEPLOY
from calllabs.utils.logger import logger


def singleton(cls):
    _instances={}

    def getinstance(*args, **kwargs):          
        singleton = kwargs.pop('singleton', True)
        args_key = tuple(args)
        if singleton:
            if (cls, args_key) not in _instances:
                 _instances[(cls, args_key)] = cls(*args, **kwargs)
            return _instances[(cls, args_key)]
        else:
            return cls(*args, **kwargs)

    return getinstance

def generic_output_formatter(*args,**kwargs):
    def decorator(func):
        @wraps(func)
        async def wrapper(*p_args, **p_kwargs):
            count = kwargs.get("count",False)
            try:
                result = await func(*p_args, **p_kwargs)
                if result is None:
                    raise Exception(kwargs.get("failed_message", "Operation failed."))
                if count:
                    result = {"data":result[0],"total_count":result[1]}

                status,error = "success",None
                message = kwargs.get("message",None)
                # logger.info(message)
            except Exception as e:
                result = None
                status,error = "failed",str(e)
                # logger.error(error)
                message = kwargs.get("failed_message",None)

            final_result = {"result":result,"status":status,"message":message,"error":error}
            if (isinstance(result,dict) and result.get("overwrite",False)):
                result.pop('overwrite',None)
                if result.get("modify",False):
                    result.pop('modify',None)
                    final_result.update({'message':result.get("message",message)})
                    final_result.update({'status':result.get("status",status)})
                    final_result.update({"result":result})
                else:
                    final_result.update(result)
                    final_result.update({"result":None})
            if not DEV:
                final_result.pop("error",None)
            return final_result
        return wrapper
    return decorator


def generate_otp(length=6):
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])

def strtobool(value: str) -> int:
    """Convert a string representation of truth to integer 1 (true) or 0 (false).
    Returns 1 for True values: 'y', 'yes', 't', 'true', 'on', '1'.
    Returns 0 for False values: 'n', 'no', 'f', 'false', 'off', '0'.
    Otherwise raises ValueError.
    """

    val = value.lower()
    if val in ("y", "yes", "t", "true", "on", "1"):
        return 1
    if val in ("n", "no", "f", "false", "off", "0"):
        return 0
    raise ValueError(f"invalid truth value: {value:s}")