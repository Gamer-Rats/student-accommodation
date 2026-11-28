"""Home/navigation regression tests for the NestLink Sprint 3 polish."""

import re
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.middleware.sessions import SessionMiddleware

from app.dependencies.auth import get_current_user
from app.dependencies.session import get_session
from app.routers import router, static_files


@pytest.fixture
def home_setup():
    current = {"role": "student"}

    def fake_user():
        return SimpleNamespace(id=1, username="HomeTester", role=current["role"])

    app = FastAPI()
    app.add_middleware(SessionMiddleware, secret_key="home-navigation-test-secret")
    app.include_router(router)
    app.mount("/static", static_files, name="static")
    app.dependency_overrides[get_current_user] = fake_user
    app.dependency_overrides[get_session] = lambda: None

    with TestClient(app, follow_redirects=False) as client:
        yield client, current


@pytest.mark.parametrize("role", ["student", "landlord", "admin"])
def test_home_route_works_for_all_roles(home_setup, role):
    client, current = home_setup
    current["role"] = role
    response = client.get("/app/home")
    assert response.status_code == 200
    assert "NestLink" in response.text
    assert 'href="http://testserver/app/home"' in response.text
    assert 'href="http://testserver/docs"' not in response.text
    assert 'Open API docs' not in response.text
    assert 'API docs' not in response.text
    assert 'css/home.css' in response.text
    assert 'id="home-heading"' in response.text


def test_legacy_app_route_is_absent(home_setup):
    client, _ = home_setup
    response = client.get("/app")
    assert response.status_code == 404
    assert not response.is_redirect


def test_student_home_links(home_setup):
    client, current = home_setup
    current["role"] = "student"
    html = client.get("/app/home").text
    assert "Browse accommodation" in html
    assert 'href="http://testserver/app/listings"' in html
    assert "My listings" not in html
    assert "Pending reviews" not in html


def test_landlord_home_links(home_setup):
    client, current = home_setup
    current["role"] = "landlord"
    html = client.get("/app/home").text
    assert "Manage my listings" in html
    assert 'href="http://testserver/app/landlord/listings/new"' in html
    assert 'href="http://testserver/app/landlord/inbox"' in html
    assert "Pending reviews" not in html


def test_admin_home_links(home_setup):
    client, current = home_setup
    current["role"] = "admin"
    html = client.get("/app/home").text
    assert "Manage all listings" in html
    assert 'href="http://testserver/admin/listings?status=pending"' in html
    assert 'href="http://testserver/admin/listings?status=inactive"' in html
    assert "Browse accommodation" not in html


def test_admin_legacy_dashboard_has_no_docs_navigation(home_setup):
    client, current = home_setup
    current["role"] = "admin"
    html = client.get("/admin").text
    assert 'href="http://testserver/docs"' not in html
    assert "Open API docs" not in html


def test_home_nav_does_not_redirect_to_legacy_page(home_setup):
    client, current = home_setup
    current["role"] = "student"
    html = client.get("/app/home").text
    nav = re.search(r'<nav class="app-topnav".*?</nav>', html, flags=re.DOTALL)
    assert nav is not None
    assert re.search(r'href="[^"]*/app/home"', nav.group())
    assert not re.search(r'href="[^"]*/app"', nav.group())


def test_api_docs_still_accessible_to_direct_url(home_setup):
    client, _ = home_setup
    response = client.get("/docs")
    assert response.status_code == 200
    assert "Swagger UI" in response.text
