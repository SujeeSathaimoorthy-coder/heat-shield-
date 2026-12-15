"""Password screen for the Heat Shield app.

The password is NOT in the code or on GitHub. It is kept in Streamlit "secrets":
- Online (Streamlit Cloud): App settings -> Secrets -> APP_PASSWORD = "your-password"
- On your computer: a file .streamlit/secrets.toml with the same line
  (that file is listed in .gitignore, so it is never uploaded)

If no password is set at all, the app stays open (handy when testing on your own computer).
"""

import hmac

import streamlit as st


def _expected_password():
    try:
        return st.secrets.get("APP_PASSWORD", "")
    except Exception:          # no secrets file at all
        return ""


def check_password():
    """Show a password box. Returns True once the right password is typed."""
    expected = _expected_password()
    if not expected:
        return True
    if st.session_state.get("password_ok"):
        return True

    typed = st.text_input("Password", type="password",
                          help="Ask ChiEAC or the Heat Shield team for the password.")
    if typed:
        # compare_digest checks safely, without giving hints about how close a guess was
        if hmac.compare_digest(typed, expected):
            st.session_state["password_ok"] = True
            st.rerun()
        else:
            st.error("That password is not right. Please try again.")
    return False