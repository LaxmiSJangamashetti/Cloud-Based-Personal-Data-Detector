import hashlib
import hmac
import os
from typing import MutableMapping, Any

# Local credentials (no personal info such as email, phone, or Aadhaar stored in Supabase)
AUTH_USERNAME = os.getenv("APP_USERNAME", "Laxmi")
_AUTH_PASSWORD_HASH = hashlib.sha256(
    os.getenv("APP_PASSWORD", "Laxmi@123").encode("utf-8")
).hexdigest()


def verify_credentials(username: str, password: str) -> bool:
    """Validate login credentials locally using constant-time comparison."""
    if not username or not password:
        return False

    username_match = hmac.compare_digest(username.strip(), AUTH_USERNAME)
    password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
    password_match = hmac.compare_digest(password_hash, _AUTH_PASSWORD_HASH)

    return username_match and password_match


def init_auth_state(session_state: MutableMapping[str, Any]) -> None:
    """Initialize authentication keys in Streamlit session state."""
    if "authenticated" not in session_state:
        session_state["authenticated"] = False
    if "username" not in session_state:
        session_state["username"] = None


def login_user(session_state: MutableMapping[str, Any], username: str) -> None:
    """Mark the session as authenticated for the given username."""
    session_state["authenticated"] = True
    session_state["username"] = username.strip()


def logout_user(session_state: MutableMapping[str, Any]) -> None:
    """Clear authentication keys from session state."""
    session_state["authenticated"] = False
    session_state["username"] = None
