"""
streamlit_app/hosting.py
─────────────────────────────────────────────────────────────────────────────
What a public, hosted deployment needs: Streamlit secrets exposed as the
environment variables the pipeline reads, and an optional shared password so
strangers can't spend the API quota.
─────────────────────────────────────────────────────────────────────────────
"""
from __future__ import annotations

import hmac
import os
from typing import Any, Mapping

import streamlit as st


def export_secrets(secrets: Mapping[str, Any]) -> None:
    """Copy top-level scalar secrets into os.environ; real env vars win."""
    for key, value in secrets.items():
        if isinstance(value, (str, int, float, bool)):
            os.environ.setdefault(key, str(value))


def load_streamlit_secrets() -> None:
    try:
        export_secrets(dict(st.secrets))
    except FileNotFoundError:  # no secrets.toml: a local or container run
        pass


def password_matches(entered: str, expected: str) -> bool:
    return hmac.compare_digest(entered.encode(), expected.encode())


def require_password() -> None:
    """Stop the page until APP_PASSWORD is entered. No-op when it is unset."""
    expected = os.environ.get("APP_PASSWORD", "")
    if not expected or st.session_state.get("authenticated"):
        return
    with st.form("login"):
        entered = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        if password_matches(entered, expected):
            st.session_state.authenticated = True
            st.rerun()
        st.error("Wrong password.")
    st.stop()
