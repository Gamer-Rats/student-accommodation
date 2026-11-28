
"""Shallow scenario smoke tests."""

import re

from fastapi.testclient import TestClient

from app.main import app
from app.seed import seed


def setup_module() -> None:
    seed(reset=True)


client = TestClient(app)


def browser_login(
    browser,
    username,
    password,
):
    """Sign in using the CSRF-protected browser form."""

    login_page = browser.get("/login")

    assert login_page.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        login_page.text,
    )

    assert match is not None, (
        "Login form is missing its CSRF token"
    )

    csrf_token = match.group(1)

    return browser.post(
        "/login",
        data={
            "username": username,
            "password": password,
            "csrf_token": csrf_token,
        },
    )


def test_health_ok():
    response = client.get("/health")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "ok"
    assert body["scenario"] == "student-accommodation"


def test_login_admin():
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "admin-dev",
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"
    assert "password" not in response.json()["user"]


def test_student_browse():
    login = client.post(
        "/api/auth/login",
        json={
            "email": "student@example.com",
            "password": "stud-dev",
        },
    )

    token = login.json()["access_token"]

    response = client.get(
        "/api/student/listings",
        headers={
            "Authorization": f"Bearer {token}"
        },
    )

    assert response.status_code == 200

    assert isinstance(
        response.json()["listings"],
        list,
    )


def test_student_can_follow_listings_link_after_browser_sign_in():
    with TestClient(
        app,
        base_url="http://testserver/local",
        root_path="/local",
    ) as browser:

        home = browser_login(
            browser,
            "student",
            "stud-dev",
        )

        assert home.url.path == "/local/app/home"

        listings_url = (
            "http://testserver/local/app/listings"
        )

        assert (
            f'href="{listings_url}"'
            in home.text
        )

        response = browser.get(listings_url)

        filtered = browser.get(
            listings_url,
            params={
                "max_price": 3000,
            },
        )

        api_response = browser.get(
            "/api/student/listings"
        )

    assert response.status_code == 200

    assert response.headers[
        "content-type"
    ].startswith("text/html")

    assert "Verified Active Flat" in response.text

    assert filtered.status_code == 200

    assert (
        "No student listings are available"
        in filtered.text
    )

    assert api_response.status_code == 200

    assert isinstance(
        api_response.json()["listings"],
        list,
    )


def test_admin_can_follow_and_filter_listings_after_browser_sign_in():
    with TestClient(app) as browser:

        home = browser_login(
            browser,
            "admin",
            "admin-dev",
        )

        assert home.url.path == "/app/home"

        listings_url = (
            "http://testserver/admin/listings"
        )

        assert (
            f'href="{listings_url}"'
            in home.text
        )

        response = browser.get(listings_url)

        pending = browser.get(
            listings_url,
            params={
                "status": "pending",
            },
        )

        api_response = browser.get(
            "/api/admin/listings"
        )

        assert response.status_code == 200
        assert "Verified Active Flat" in response.text
        assert "Pending Unit" in response.text

        assert pending.status_code == 200
        assert "Pending Unit" in pending.text

        assert (
            "Verified Active Flat"
            not in pending.text
        )

        assert api_response.status_code == 200

        assert len(
            api_response.json()["listings"]
        ) == 2

        browser.get("/logout")

        assert browser.get(
            listings_url
        ).status_code == 401

        unauthorized = browser.get(
            "/api/admin/listings"
        )

        assert unauthorized.status_code == 401

        assert unauthorized.json() == {
            "detail": "Authentication required"
        }


def test_student_cannot_open_admin_listings():
    with TestClient(app) as browser:

        browser_login(
            browser,
            "student",
            "stud-dev",
        )

        assert browser.get(
            "/admin/listings"
        ).status_code == 401

        assert browser.get(
            "/api/admin/listings"
        ).status_code == 403
