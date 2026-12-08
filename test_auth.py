from pathlib import Path

from auth import init_auth_state, login_user, logout_user, verify_credentials


def test_verify_credentials():
    assert verify_credentials("Laxmi", "Laxmi@123") is True
    assert verify_credentials(" Laxmi ", "Laxmi@123") is True
    assert verify_credentials("laxmi", "Laxmi@123") is False
    assert verify_credentials("Laxmi", "wrong") is False
    assert verify_credentials("", "Laxmi@123") is False
    assert verify_credentials("Laxmi", "") is False


def test_session_state_helpers():
    state = {}
    init_auth_state(state)
    assert state == {"authenticated": False, "username": None}

    login_user(state, "Laxmi")
    assert state == {"authenticated": True, "username": "Laxmi"}

    logout_user(state)
    assert state == {"authenticated": False, "username": None}


def test_no_masked_preview_and_login_gate_in_app():
    app_source = Path("app.py").read_text(encoding="utf-8")
    assert "masked_preview" not in app_source
    gate_idx = app_source.index('if not st.session_state.get("authenticated", False):')
    stop_idx = app_source.index("st.stop()", gate_idx)
    sidebar_idx = app_source.index("with st.sidebar:")
    supabase_idx = app_source.index("from supabase_client import supabase")
    assert gate_idx < stop_idx < supabase_idx < sidebar_idx


if __name__ == "__main__":
    test_verify_credentials()
    test_session_state_helpers()
    test_no_masked_preview_and_login_gate_in_app()
    print("All auth and login gate tests passed!")
