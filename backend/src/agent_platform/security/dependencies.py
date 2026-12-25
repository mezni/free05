from typing import Annotated, Any
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from agent_platform.identity.infrastructure.jwt_validator import (
    InvalidTokenError,
    JwtValidator,
    TokenSettings,
)
from agent_platform.security.principal import Principal

bearer_scheme = HTTPBearer(auto_error=False)


def get_jwt_validator(request: Request) -> JwtValidator:
    validator = getattr(request.app.state, "jwt_validator", None)

    if validator is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is not initialized",
        )

    return validator


async def get_current_principal(
    request: Request,
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    validator: Annotated[JwtValidator, Depends(get_jwt_validator)],
) -> Principal:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        claims = validator.validate(credentials.credentials)

        # These claims are accepted only if issued by the trusted
        # identity provider and covered by the verified JWT signature.
        user_id = UUID(claims["user_id"])
        tenant_id = UUID(claims["tenant_id"])

        team_ids = frozenset(UUID(team_id) for team_id in claims.get("team_ids", []))

        roles = frozenset(claims.get("roles", []))

        return Principal(
            user_id=user_id,
            tenant_id=tenant_id,
            subject=claims["sub"],
            email=claims.get("email"),
            roles=roles,
            team_ids=team_ids,
        )

    except (InvalidTokenError, KeyError, ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


CurrentPrincipal = Annotated[
    Principal,
    Depends(get_current_principal),
]
