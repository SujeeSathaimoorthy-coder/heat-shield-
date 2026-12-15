"""Tests for the password screen (password_gate.py), run on the real app."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
PASSWORD = "test-password-123"


def start_app(password=PASSWORD):
    at = AppTest.from_file(APP, default_timeout=60)
    if password:
        at.secrets["APP_PASSWORD"] = password
    return at.run()


def test_app_is_locked_until_password_typed():
    at = start_app()
    assert len(at.text_input) == 1 and at.text_input[0].label == "Password"
    assert len(at.tabs) == 0                       # survey, upload, results are hidden
    assert len(at.get("download_button")) == 0


def test_wrong_password_is_refused():
    at = start_app()
    at.text_input[0].input("wrong").run()
    assert any("not right" in e.value for e in at.error)
    assert len(at.tabs) == 0


def test_right_password_opens_the_app():
    at = start_app()
    at.text_input[0].input(PASSWORD).run()
    assert not at.exception
    assert len(at.tabs) == 3
    assert len(at.get("download_button")) == 8


def test_no_password_set_means_open():
    """On your own computer with no secrets file, the app opens straight away."""
    at = start_app(password=None)
    assert len(at.tabs) == 3