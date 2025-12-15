"""Authentication package."""
from .auth_service import (
    AuthService,
    Token,
    TokenData,
    UserCreate,
    UserResponse,
    get_current_user,
    get_current_active_user
)

# Export standalone functions for convenience
def create_access_token(data: dict):
    """Create JWT access token."""
    return AuthService.create_access_token(data)

def verify_token(token: str):
    """Verify JWT token."""
    return AuthService.verify_token(token)

def create_user(db, username: str, email: str, full_name: str, password: str, tier: str = "bronze"):
    """Create a new user with subscription."""
    from .auth_service import UserCreate
    user_data = UserCreate(username=username, email=email, password=password, full_name=full_name)
    return AuthService.create_user(db, user_data)

def authenticate_user(db, username: str, password: str):
    """Authenticate a user."""
    return AuthService.authenticate_user(db, username, password)

__all__ = [
    "AuthService",
    "Token",
    "TokenData",
    "UserCreate",
    "UserResponse",
    "get_current_user",
    "get_current_active_user",
    "create_access_token",
    "verify_token",
    "create_user",
    "authenticate_user"
]
