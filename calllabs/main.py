import uvicorn
from datetime import datetime
from zoneinfo import ZoneInfo
from calllabs import exceptions
from calllabs.config.api import *
from pydantic import ValidationError
from fastapi.responses import JSONResponse
from fastapi import FastAPI, Request,status
from starlette.middleware import Middleware
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from starlette_context.middleware import RawContextMiddleware


from calllabs.utils.logger import logger
from calllabs.models.errors import ErrorResponse
from calllabs.routers import authentication_router, tests_router, categories_router, packages_router, cart_router, orders_router, reports_and_dashboard_router, coupons_router, user_management_router
from calllabs.config.constants import API_HOST,API_PORT,RELOAD
from calllabs.telemetry import setup_telemetry                                    # ← add
from calllabs.telemetry.traceback_middleware import ExceptionTracebackMiddleware  # ← add



middlewares = []
middlewares = [Middleware(RawContextMiddleware)]
middlewares.append(Middleware(ExceptionTracebackMiddleware))  
middlewares.append(
    Middleware(
        CORSMiddleware,
        allow_origin_regex=ALLOW_ORIGIN_REGEX,
        allow_credentials=ALLOW_CREDENTIALS,
        allow_methods=ALLOW_METHODS,
        allow_headers=ALLOW_HEADERS
    )
)

app = FastAPI(
            **API_CONFIG,
            # lifespan=lambda _: lifespan_context(),
            middleware=middlewares,
            swagger_ui_parameters={"docExpansion": "none",
                                   "syntaxHighlight.theme": "obsidian"},
              )
setup_telemetry(app)
@app.exception_handler(exceptions.APIBaseException)
def calllabs_api_exception_handler(
    request: Request, exception: exceptions.APIBaseException
):
    """Returns an HTTP error code associated to given exception."""
    # logger.error("Error response %s: %s", exception.status_code, exception.msg)
    return JSONResponse(
        status_code=exception.status_code,
        content=jsonable_encoder(ErrorResponse(request, exception)),
        headers=exception.headers,
    )

@app.exception_handler(ValidationError)
def pydantic_validation_error_handler(request: Request, exception: ValidationError):
    """Returns `400 Bad Request` http error status code in case Pydantic detects validation issues
    with supplied payloads or parameters."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=jsonable_encoder(ErrorResponse(request, exception)),
    )


@app.get(API_CONFIG.get('prefix') + "/heartbeat", tags=["Health Check"])
async def heartbeat():
    """
    Endpoint to check if the API is running with a timestamp in IST.
    """
    ist_time = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    return JSONResponse(
        content={
            "status": "UP",
            "message": "API is running!",
            "timestamp": ist_time
        }
    )

app.include_router(authentication_router,prefix=API_CONFIG.get('prefix'))
app.include_router(user_management_router,prefix=API_CONFIG.get('prefix'))
app.include_router(tests_router,prefix=API_CONFIG.get('prefix'))
app.include_router(categories_router,prefix=API_CONFIG.get('prefix'))
app.include_router(packages_router,prefix=API_CONFIG.get('prefix'))
app.include_router(cart_router,prefix=API_CONFIG.get('prefix'))
app.include_router(orders_router,prefix=API_CONFIG.get('prefix'))
app.include_router(reports_and_dashboard_router, prefix=API_CONFIG.get('prefix'))
app.include_router(coupons_router, prefix=API_CONFIG.get('prefix'))





def start():
    """start function"""
    # print(API_HOST,API_PORT,RELOAD)
    uvicorn.run("calllabs.main:app", host=API_HOST, port=int(API_PORT),reload=RELOAD,workers=6)
