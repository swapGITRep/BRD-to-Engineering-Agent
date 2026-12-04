"""Unit tests for streamlit_app/hosting.py."""
from __future__ import annotations

import os

from streamlit_app.hosting import export_secrets, password_matches


def test_export_secrets_sets_scalars_without_overriding_env(monkeypatch):
    monkeypatch.setenv("HOSTING_TEST_SET", "from-env")
    monkeypatch.delenv("HOSTING_TEST_NEW", raising=False)
    export_secrets({"HOSTING_TEST_SET": "from-secrets", "HOSTING_TEST_NEW": 5, "section": {"a": 1}})
    assert os.environ["HOSTING_TEST_SET"] == "from-env"
    assert os.environ.pop("HOSTING_TEST_NEW") == "5"
    assert "section" not in os.environ


def test_password_matches():
    assert password_matches("s3cret", "s3cret")
    assert not password_matches("wrong", "s3cret")
    assert not password_matches("", "s3cret")
