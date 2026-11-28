"""Task #55: regression checks for production account safety."""

import json
from types import SimpleNamespace

import pytest
from sqlmodel import Session, select

from app.models.user import User
from app.utilities.security import verify_password


def test_default_development_seed_is_forbidden_in_production(monkeypatch):
    import app.seed as seed_module

    monkeypatch.setattr(seed_module, "get_settings", lambda: SimpleNamespace(env="production"))
    with pytest.raises(RuntimeError, match="disabled in production"):
        seed_module.seed()


def test_config_panel_is_disabled_in_production_even_with_password(monkeypatch):
    from app.routers import server_config

    monkeypatch.setattr(server_config, "get_settings", lambda: SimpleNamespace(
        env="production", config_password="still-do-not-enable"
    ))
    assert server_config._panel_enabled() is False


def test_config_panel_remains_available_in_development(monkeypatch):
    from app.routers import server_config

    monkeypatch.setattr(server_config, "get_settings", lambda: SimpleNamespace(
        env="development", config_password="local-only"
    ))
    assert server_config._panel_enabled() is True


def test_production_bootstrap_rejects_weak_credentials(monkeypatch):
    from app import production_bootstrap as bootstrap

    monkeypatch.setattr(bootstrap, "get_settings", lambda: SimpleNamespace(env="production"))
    monkeypatch.setenv("BOOTSTRAP_USERS_JSON", json.dumps([{
        "username": "admin_demo", "email": "admin-demo@example.org",
        "password": "admin-dev", "role": "admin",
    }]))
    with pytest.raises(RuntimeError, match="16 characters"):
        bootstrap.bootstrap_users_from_environment()


def test_production_bootstrap_creates_only_explicit_users_and_is_idempotent(monkeypatch, test_session):
    from app import production_bootstrap as bootstrap

    monkeypatch.setattr(bootstrap, "get_settings", lambda: SimpleNamespace(env="production"))
    monkeypatch.setattr(bootstrap, "engine", test_session.bind)
    monkeypatch.setattr(bootstrap, "ensure_db_and_tables", lambda: None)
    monkeypatch.setenv("BOOTSTRAP_USERS_JSON", json.dumps([{
        "username": "admin_demo", "email": "admin-demo@example.org",
        "password": "UniquePasswordForDemo-2026-A", "role": "admin",
    }]))

    assert bootstrap.bootstrap_users_from_environment() == 1
    assert bootstrap.bootstrap_users_from_environment() == 0
    with Session(test_session.bind) as db:
        users = list(db.exec(select(User)).all())
    assert len(users) == 1
    assert users[0].role == "admin"
    assert verify_password("UniquePasswordForDemo-2026-A", users[0].password)


def test_prod_render_start_does_not_seed_demo_users():
    from pathlib import Path

    render = Path("render.yaml").read_text(encoding="utf-8")
    assert "python manage.py init --no-drop --no-seed" in render


def test_cli_refuses_destructive_production_init(monkeypatch):
    import argparse
    from app import cli
    from app import config

    monkeypatch.setattr(config, "get_settings", lambda: SimpleNamespace(env="production"))
    with pytest.raises(SystemExit, match="Refusing to drop production tables"):
        cli.cmd_init(argparse.Namespace(drop=True, seed=False))
