"""Importing required libraries"""

import os
from dotenv import load_dotenv

from calllabs.config.constants import DEV,UPPERCASE_FALSE_STRINGS,DEPLOY

load_dotenv(override=False)

# Configuration settings for the API
API_CONFIG = {
            "title":"API's for CallLabs",  # title of the CallLabs API
            "description":"API to perform the business logic for CallLabs",  # brief description of the API
            "version":"0.1.0",  # version number of the API
            "prefix":"/api/v1/calllabs",  # prefix for the API endpoints
            "docs_url":"/api/v1/calllabs/docs",  # URL for the API documentation
            "openapi_url":"/api/v1/calllabs/openapi.json"  # URL for the OpenAPI specification
            }


# Allow methods, headers, origin regex, and credentials from environment variables
ALLOW_METHODS = os.environ.get("ALLOW_METHODS", "*").split(",")  # allowed HTTP methods
ALLOW_HEADERS = os.environ.get("ALLOW_HEADERS", "*").split(",")  # allowed HTTP headers
ALLOW_ORIGIN_REGEX = os.environ.get("ALLOW_ORIGIN_REGEX",".*")  # regex pattern for allowed origins
ALLOW_CREDENTIALS = os.environ.get("ALLOW_CREDENTIALS", "true").upper().strip() not in (UPPERCASE_FALSE_STRINGS)  # allow credentials or not

if DEPLOY:
    API_CONFIG.update({"docs_url":None})
    API_CONFIG.update({"openapi_url":None})
    
# List of exports from this module
__all__ = ["API_CONFIG",
           "ALLOW_METHODS",
           "ALLOW_HEADERS",
           "ALLOW_ORIGIN_REGEX",
           "ALLOW_CREDENTIALS"]
