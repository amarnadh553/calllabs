from contextlib import contextmanager
from functools import wraps
from typing import Callable, Generator, Sequence

from opentelemetry import trace
from opentelemetry.trace import Span, Status, StatusCode

__all__ = ["trace_block", "trace_calls"]


def _get_tracer() -> trace.Tracer:
    return trace.get_tracer("calllabs-api")

@contextmanager
def trace_block(name: str, /,**attributes) -> Generator[Span, None, None]:
    tracer = _get_tracer()
    with tracer.start_as_current_span(name) as span:
        for k, v in attributes.items():
            span.set_attribute(k, str(v))
        try:
            yield span
            span.set_status(Status(StatusCode.OK))
        except Exception as exc:
            span.set_status(Status(StatusCode.ERROR, str(exc)))
            span.record_exception(exc)

def trace_calls(args: Sequence[int] | Callable | None = None, kwargs: Sequence[str] | None = None) -> Callable:
    def decorator(func: Callable) -> Callable:
        import asyncio
        @wraps(func)
        async def async_wrapper(*_args, **_kwargs):
            with trace_block(func.__qualname__) as span:
                span.set_attribute("call.module", func.__module__)
                span.set_attribute("call.name", func.__name__)
                span.set_attribute("call.qualname", func.__qualname__)
                if args:
                    l = len(_args)
                    span.set_attribute("call.args",str([str(_args[i]) for i in args if i < l]))
                if kwargs:span.set_attribute("call.kwargs", str({k: str(_kwargs[k]) for k in kwargs if k in _kwargs}))
                return await func(*_args, **_kwargs)

        @wraps(func)
        def sync_wrapper(*_args, **_kwargs):
            with trace_block(func.__qualname__) as span:
                span.set_attribute("call.module", func.__module__)
                span.set_attribute("call.name", func.__name__)
                span.set_attribute("call.qualname", func.__qualname__)
                if args:
                    l = len(_args)
                    span.set_attribute("call.args", str([str(_args[i]) for i in args if i < l]))
                if kwargs:
                    span.set_attribute("call.kwargs", str({k: str(_kwargs[k]) for k in kwargs if k in _kwargs}))
                return func(*_args, **_kwargs)
        import inspect
        return async_wrapper if inspect.iscoroutinefunction(func) else sync_wrapper
    if isinstance(args, Callable):
        func = args
        args = None
        return decorator(func)
    return decorator