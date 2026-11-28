"""One-time, private production account bootstrap for the demonstration.

There are deliberately NO hard-coded production usernames or passwords.
Remove BOOTSTRAP_USERS_JSON from the host after the first successful startup.
"""

from __future__ import annotations

import json
import os

from sqlmodel import Session, select

from app.config import get_settings
from app.database import engine, ensure_db_and_tables
from app.models.user import User
from app.utilities.security import encrypt_password


_DEVELOPMENT_EMAILS = {
    "admin@example.com",
    "student@example.com",
    "incoming@example.com",
    "landlord@example.com",
    "landlord2@example.com",
}
_DEVELOPMENT_PASSWORDS = {"admin-dev", "stud-dev", "land-dev"}
_VALID_ROLES = {"admin", "student", "landlord"}


def _validate_entries(raw: str) -> list[dict[str, object]]:
    try:
        entries = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("BOOTSTRAP_USERS_JSON is not valid JSON") from exc

    if not isinstance(entries, list) or not 1 <= len(entries) <= 5:
        raise RuntimeError("BOOTSTRAP_USERS_JSON must contain 1 to 5 users")

    normalized: list[dict[str, object]] = []
    names: set[str] = set()
    emails: set[str] = set()
    passwords: set[str] = set()

    for entry in entries:
        if not isinstance(entry, dict):
            raise RuntimeError("Each bootstrap user must be a JSON object")
        username = entry.get("username")
        email = entry.get("email")
        password = entry.get("password")
        role = entry.get("role")
        student_id = entry.get("student_id")
        provisional = entry.get("provisional", 0)

        if not isinstance(username, str) or not username.strip():
            raise RuntimeError("Bootstrap usernames must be non-empty")
        if not isinstance(email, str) or "@" not in email:
            raise RuntimeError("Bootstrap accounts require an email address")
        if not isinstance(password, str) or len(password) < 16:
            raise RuntimeError("Bootstrap passwords must have at least 16 characters")
        if password in _DEVELOPMENT_PASSWORDS:
            raise RuntimeError("Known development passwords are prohibited")
        if role not in _VALID_ROLES:
            raise RuntimeError("Bootstrap role must be admin, student, or landlord")
        if not isinstance(provisional, int) or provisional not in (0, 1):
            raise RuntimeError("Bootstrap provisional value must be 0 or 1")
        if student_id is not None and not isinstance(student_id, str):
            raise RuntimeError("Bootstrap student_id must be text or null")
        if role != "student" and (student_id or provisional):
            raise RuntimeError("Only students can have enrollment eligibility fields")
        if role == "student" and not (student_id or provisional):
            raise RuntimeError("A demo student needs an eligible student_id or provisional=1")

        name = username.strip()
        mail = email.strip().lower()
        if mail in _DEVELOPMENT_EMAILS:
            raise RuntimeError("Known development account emails are prohibited")
        if name.casefold() in names or mail in emails:
            raise RuntimeError("Bootstrap users must have unique usernames and emails")
        if password in passwords:
            raise RuntimeError("Bootstrap users must have distinct passwords")
        names.add(name.casefold())
        emails.add(mail)
        passwords.add(password)
        normalized.append({
            "username": name,
            "email": mail,
            "password": password,
            "role": role,
            "student_id": student_id or None,
            "provisional": provisional,
        })

    return normalized


def bootstrap_users_from_environment() -> int:
    """Insert explicitly configured users once; never reset existing passwords.

    Intended only for private, controlled demo accounts on initial production boot.
    Never logs credential values or mutates pre-existing users.
    """

    if get_settings().env.lower() not in {"production", "prod"}:
        return 0

    raw = os.environ.get("BOOTSTRAP_USERS_JSON", "").strip()
    if not raw:
        return 0

    entries = _validate_entries(raw)
    ensure_db_and_tables()

    with Session(engine) as session:
        # Refuse to bootstrap if the insecure, well-known development accounts exist.
        for known_email in _DEVELOPMENT_EMAILS:
            if session.exec(select(User).where(User.email == known_email)).first():
                raise RuntimeError(
                    "Development demo accounts exist in production; "
                    "remove or secure them before continuing"
                )

        new_users: list[User] = []
        for entry in entries:
            username = str(entry["username"])
            email = str(entry["email"])
            role = str(entry["role"])
            existing = session.exec(
                select(User).where((User.username == username) | (User.email == email))
            ).first()

            if existing is not None:
                if (existing.username, existing.email, existing.role) != (username, email, role):
                    raise RuntimeError("Bootstrap account conflicts with an existing user")
                continue

            new_users.append(User(
                username=username,
                email=email,
                password=encrypt_password(str(entry["password"])),
                role=role,
                display_name=username,
                student_id=entry["student_id"],
                provisional=int(entry["provisional"]),
            ))

        if new_users:
            session.add_all(new_users)
            session.commit()
        return len(new_users)
