"""Business rules, kept separate from the Flask routes so they're easy to test."""

from __future__ import annotations

import re
import secrets
import sqlite3
import string
from urllib.parse import urlparse

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
ALIAS_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
RESERVED = {"api", "static", "stats"}


class ValidationError(ValueError):
    pass


def normalize_url(url: str) -> str:
    url = url.strip()
    if url and "://" not in url:
        url = "https://" + url
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or "." not in parsed.netloc:
        raise ValidationError("Please enter a valid URL (http or https).")
    if len(url) > 2048:
        raise ValidationError("URL is too long.")
    return url


def generate_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


def create_link(db: sqlite3.Connection, url: str, alias: str | None = None) -> sqlite3.Row:
    url = normalize_url(url)
    if alias:
        if not ALIAS_RE.match(alias) or alias.lower() in RESERVED:
            raise ValidationError("Invalid alias: use 3 to 32 letters, numbers, '-' or '_'.")
        candidates = [alias]
    else:
        candidates = [generate_code() for _ in range(5)]

    for code in candidates:
        try:
            db.execute("INSERT INTO links (code, url) VALUES (?, ?)", (code, url))
            db.commit()
            return get_link(db, code)
        except sqlite3.IntegrityError:
            continue  # code already exists, try the next one
    raise ValidationError("This alias is already taken." if alias else "Please try again.")


def get_link(db: sqlite3.Connection, code: str) -> sqlite3.Row | None:
    return db.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()


def register_click(db: sqlite3.Connection, link: sqlite3.Row, referrer: str | None) -> None:
    db.execute("UPDATE links SET clicks = clicks + 1 WHERE id = ?", (link["id"],))
    db.execute(
        "INSERT INTO clicks (link_id, referrer) VALUES (?, ?)", (link["id"], (referrer or "")[:500])
    )
    db.commit()


def clicks_per_day(db: sqlite3.Connection, link_id: int, days: int = 7) -> list[sqlite3.Row]:
    return db.execute(
        """
        SELECT date(clicked_at) AS day, COUNT(*) AS total
        FROM clicks
        WHERE link_id = ? AND clicked_at >= datetime('now', ?)
        GROUP BY day ORDER BY day
        """,
        (link_id, f"-{days} days"),
    ).fetchall()


def recent_links(db: sqlite3.Connection, limit: int = 10) -> list[sqlite3.Row]:
    return db.execute("SELECT * FROM links ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
