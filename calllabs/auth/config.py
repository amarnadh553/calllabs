"""
calllabs/auth/config.py
=======================
Single source of truth for all auth/RBAC feature flags.

.env controls:
    AUTH_ENABLED=true   → JWT validation is enforced on protected routes
    AUTH_ENABLED=false  → All protected routes become open (dev/testing only)

    RBAC_ENABLED=true   → Role + permission checks enforced on top of auth
    RBAC_ENABLED=false  → Only JWT identity checked; roles/permissions ignored

    JWT_SECRET_KEY      → Override the signing secret (required in production)
    JWT_ALGORITHM       → HS256 (default, can override)
    ACCESS_TOKEN_EXPIRE_MINUTES  → default 30
    REFRESH_TOKEN_EXPIRE_DAYS    → default 7

Behaviour matrix:
┌──────────────┬──────────────┬──────────────────────────────────────────────┐
│ AUTH_ENABLED │ RBAC_ENABLED │ Effect                                       │
├──────────────┼──────────────┼──────────────────────────────────────────────┤
│    false     │    any       │ All routes open — no token required (dev)    │
│    true      │    false     │ Token required, but roles ignored (any user) │
│    true      │    true      │ Full enforcement: token + role + permission  │
└──────────────┴──────────────┴──────────────────────────────────────────────┘
"""
# Standard library
import os
import logging

logger = logging.getLogger(__name__)


def _strtobool(val: str | bool | None) -> bool:
    """Convert env string to bool. Accepts '1','true','yes','on' as True."""
    if isinstance(val, bool):
        return val
    if val is None:
        return False
    return str(val).strip().lower() in ("1", "true", "yes", "on")


# Feature flags
AUTH_ENABLED: bool = _strtobool(os.getenv("AUTH_ENABLED", "true"))
RBAC_ENABLED: bool = _strtobool(os.getenv("RBAC_ENABLED", "true"))

# JWT settings
JWT_SECRET_KEY: str = os.getenv(
    "JWT_SECRET_KEY",
    "hdhfh5jdnb7a9563b93f7099f6f0f4caa6cf63b88e8d3e7",  # override in prod!
)
JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS: int   = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

# Startup log 
_auth_status  = "ENABLED"  if AUTH_ENABLED  else "DISABLED ⚠ (dev mode — all routes open)"
_rbac_status  = "ENABLED"  if RBAC_ENABLED  else "DISABLED (roles not enforced)"
logger.info("[CallLabs Auth] AUTH=%s | RBAC=%s", _auth_status, _rbac_status)