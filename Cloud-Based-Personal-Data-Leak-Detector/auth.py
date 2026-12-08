import re
import time
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from postgrest.exceptions import APIError

from supabase_client import supabase


USERNAME_PATTERN = re.compile(r"^[a-z0-9_.-]{3,30}$")
MIN_PASSWORD_LENGTH = 10
MAX_PASSWORD_LENGTH = 128
MAX_FAILED_ATTEMPTS = 5
LOCK_MINUTES = 15
SESSION_HOURS = 8

COMMON_PASSWORDS = {
    "password", "password1", "password123", "passw0rd123",
    "1234567890", "12345678910", "qwertyuiop", "qwerty12345",
    "letmein123", "welcome123", "admin12345", "iloveyou123",
}

INVALID_LOGIN_MESSAGE = "Invalid username or password."
LOCKED_MESSAGE = (
    "Too many failed attempts. "
    "Please wait a few minutes and try again."
)

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash("timing-equalisation-placeholder")


def normalize_username(username):
    return (username or "").strip().lower()


def validate_registration(username, password, confirm_password):
    username = normalize_username(username)

    if not USERNAME_PATTERN.match(username):
        return (
            "Username must be 3 to 30 characters and may contain only "
            "letters, numbers, dots, underscores and hyphens. "
            "Please do not use an email address."
        )

    if len(re.findall(r"\d", username)) >= 7:
        return (
            "Username looks like a phone number. "
            "Please choose a name that does not identify you."
        )

    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."

    if len(password) > MAX_PASSWORD_LENGTH:
        return f"Password must be at most {MAX_PASSWORD_LENGTH} characters long."

    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number."

    if username in password.lower():
        return "Password must not contain your username."

    if password.lower() in COMMON_PASSWORDS:
        return "That password is too common. Please choose a stronger one."

    if password != confirm_password:
        return "Passwords do not match."

    return None


def create_user(username, password):
    try:
        supabase.table("app_users").insert({
            "username": username,
            "password_hash": hasher.hash(password)
        }).execute()
    except APIError as error:
        code = getattr(error, "code", None)
        if code == "23505" or "duplicate key" in str(error).lower():
            return "That username is already taken. Please choose another one."
        return "Registration failed. Please try again."
    return None


def fetch_user(username):
    response = (
        supabase.table("app_users")
        .select("id,username,password_hash,failed_attempts,locked_until")
        .eq("username", username)
        .limit(1)
        .execute()
    )
    return response.data[0] if response.data else None


def parse_time(value):
    if not value:
        return None
    return pd.to_datetime(value, utc=True).to_pydatetime()


def record_failure(row, now):
    attempts = (row.get("failed_attempts") or 0) + 1
    changes = {"failed_attempts": attempts}

    if attempts >= MAX_FAILED_ATTEMPTS:
        changes = {
            "failed_attempts": 0,
            "locked_until": (
                now + timedelta(minutes=LOCK_MINUTES)
            ).isoformat()
        }

    supabase.table("app_users").update(changes).eq("id", row["id"]).execute()


def record_success(row, password):
    changes = {}

    if row.get("failed_attempts") or row.get("locked_until"):
        changes["failed_attempts"] = 0
        changes["locked_until"] = None

    if hasher.check_needs_rehash(row["password_hash"]):
        changes["password_hash"] = hasher.hash(password)

    if changes:
        supabase.table("app_users").update(changes).eq("id", row["id"]).execute()


def authenticate(username, password):
    row = fetch_user(normalize_username(username))

    if row is None:
        try:
            hasher.verify(DUMMY_HASH, password)
        except (VerificationError, InvalidHashError):
            pass
        return None, INVALID_LOGIN_MESSAGE

    now = datetime.now(timezone.utc)
    locked_until = parse_time(row.get("locked_until"))

    if locked_until and locked_until > now:
        return None, LOCKED_MESSAGE

    try:
        hasher.verify(row["password_hash"], password)
    except (VerificationError, InvalidHashError):
        record_failure(row, now)
        return None, INVALID_LOGIN_MESSAGE

    record_success(row, password)

    return {"id": row["id"], "username": row["username"]}, None


def current_user():
    user = st.session_state.get("auth_user")

    if user is None:
        return None

    if time.time() - user.get("login_at", 0) > SESSION_HOURS * 3600:
        st.session_state.clear()
        return None

    return user


def logout():
    st.session_state.clear()


AUTH_CSS = """
<style>

[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
    display: none;
}

.auth-hero {
    background: linear-gradient(120deg, #E6F1FF, #F0EDFF, #E7F6F2);
    border: 1px solid #E3EAF5;
    border-radius: 20px;
    padding: 30px 30px 26px;
    margin: 10px 0 22px;
    text-align: center;
}

.auth-eyebrow {
    color: #789BC8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.auth-title {
    font-size: 30px;
    font-weight: 750;
    color: #36577F;
    margin-bottom: 6px;
}

.auth-subtitle {
    font-size: 14px;
    color: #78899F;
    margin: 0;
}

.auth-note {
    text-align: center;
    color: #8A9AB0;
    font-size: 12.5px;
    margin-top: 18px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #E3EAF5;
}

.stTabs [data-baseweb="tab"] {
    color: #77869B;
    font-weight: 600;
    padding: 10px 18px;
}

.stTabs [aria-selected="true"] {
    color: #426B9B;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: #789BC8;
}

[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #E8EDF5;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 4px 15px rgba(70, 100, 140, 0.05);
}

[data-testid="stForm"] input {
    background: #FFFFFF;
    color: #26364A;
}

[data-testid="stForm"] [data-baseweb="input"] {
    border-radius: 10px;
    border-color: #E3EAF5;
    background: #FFFFFF;
}

[data-testid="stFormSubmitButton"] > button {
    background: #789BC8;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
    font-weight: 600;
    transition: 0.2s;
}

[data-testid="stFormSubmitButton"] > button:hover {
    background: #5E83B5;
    color: white;
    border: none;
}

</style>
"""


def render_register():
    form_id = st.session_state.get("register_form_id", 0)
    notice = st.session_state.pop("register_notice", None)

    if notice:
        st.success(notice)

    st.markdown("### Create your account")
    st.caption(
        "Choose a username that does not identify you. "
        "No email address or phone number is needed."
    )

    with st.form(f"register_form_{form_id}"):
        username = st.text_input(
            "Username",
            max_chars=30,
            placeholder="e.g. quiet_river",
            autocomplete="username",
            key=f"register_username_{form_id}"
        )
        password = st.text_input(
            "Password",
            type="password",
            max_chars=MAX_PASSWORD_LENGTH,
            autocomplete="new-password",
            help=(
                f"At least {MIN_PASSWORD_LENGTH} characters with a "
                "letter and a number."
            ),
            key=f"register_password_{form_id}"
        )
        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            max_chars=MAX_PASSWORD_LENGTH,
            autocomplete="new-password",
            key=f"register_confirm_{form_id}"
        )
        submitted = st.form_submit_button("Create account", width="stretch")

    if not submitted:
        return

    error = validate_registration(username, password, confirm_password)

    if error is None:
        try:
            error = create_user(normalize_username(username), password)
        except Exception:
            error = "Unable to reach the server. Please try again."

    if error:
        st.error(error)
        return

    st.session_state["register_notice"] = (
        "Account created successfully. "
        "Please go to the Login tab and sign in with your new "
        "username and password."
    )
    st.session_state["register_form_id"] = form_id + 1
    st.rerun()


def render_login():
    st.markdown("### Sign in")
    st.caption("Use the username and password you registered with.")

    with st.form("login_form"):
        username = st.text_input(
            "Username",
            max_chars=30,
            autocomplete="username",
            key="login_username"
        )
        password = st.text_input(
            "Password",
            type="password",
            max_chars=MAX_PASSWORD_LENGTH,
            autocomplete="current-password",
            key="login_password"
        )
        submitted = st.form_submit_button("Sign in", width="stretch")

    if not submitted:
        return

    if not username.strip() or not password:
        st.error("Please enter your username and password.")
        return

    try:
        user, error = authenticate(username, password)
    except Exception:
        st.error("Unable to sign in right now. Please try again.")
        return

    if error:
        st.error(error)
        return

    st.session_state["auth_user"] = {
        "id": user["id"],
        "username": user["username"],
        "login_at": time.time()
    }
    st.rerun()


def render_auth_page():
    st.markdown(AUTH_CSS, unsafe_allow_html=True)

    _, center, _ = st.columns([1, 1.7, 1])

    with center:
        st.markdown("""
        <div class="auth-hero">
            <div class="auth-eyebrow">SECURE ACCESS</div>
            <div class="auth-title">Welcome to CloudVault ☁️</div>
            <p class="auth-subtitle">
                Create an account or sign in to scan your documents privately.
            </p>
        </div>
        """, unsafe_allow_html=True)

        register_tab, login_tab = st.tabs(["Register", "Login"])

        with register_tab:
            render_register()

        with login_tab:
            render_login()

        st.markdown("""
        <div class="auth-note">
            🔒 Passwords are protected with salted Argon2id hashing.
            Your scan history is visible only to you.
        </div>
        """, unsafe_allow_html=True)


def require_login():
    user = current_user()

    if user is None:
        render_auth_page()
        st.stop()

    return user
