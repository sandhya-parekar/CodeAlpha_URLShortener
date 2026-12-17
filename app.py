"""CodeAlpha Task 1: a URL shortener built with Flask and SQLite."""
import ipaddress
import os
import re
import secrets
import sqlite3
import string
from contextlib import contextmanager
from urllib.parse import urlsplit

from flask import Flask, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.root_path, "database.db")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # reject huge requests

ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_URL_LENGTH = 2048
# One part of a domain name: letters, digits and inner hyphens.
LABEL = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$")


@contextmanager
def get_db():
    """Open a connection, commit on success, and always close it."""
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row  # access columns by name
    try:
        with conn:  # commits, or rolls back if an error occurs
            yield conn
    finally:
        conn.close()


def init_db():
    """Create the table if it does not exist yet."""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_url TEXT NOT NULL UNIQUE,
                short_code TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def is_valid_host(host):
    """Accept an IP address or a domain such as example.com."""
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass
    try:
        host = host.encode("idna").decode("ascii")  # non-English domains
    except UnicodeError:
        return False
    labels = host.rstrip(".").split(".")
    return (len(labels) >= 2
            and all(LABEL.match(label) for label in labels)
            and not labels[-1].isdigit())


def validate_url(url):
    """Return an error message, or None if the URL is acceptable."""
    if not url:
        return "Please enter a URL."
    if len(url) > MAX_URL_LENGTH:
        return f"The URL is longer than {MAX_URL_LENGTH} characters."
    if any(ch.isspace() or not ch.isprintable() for ch in url) or "\\" in url:
        return "The URL cannot contain spaces, backslashes or hidden characters."
    try:
        parts = urlsplit(url)
        parts.port  # raises ValueError for a bad port number
    except ValueError:
        return "That URL is not formatted correctly."
    if parts.scheme not in ("http", "https"):
        return "The URL must start with http:// or https://"
    if not parts.hostname or not is_valid_host(parts.hostname):
        return "Enter a real domain, for example https://example.com"
    if parts.username or parts.password:
        return "URLs containing a username or password are not allowed."
    return None


def get_or_create_code(original_url):
    """Return (short_code, created). Reuses the code for a repeated URL."""
    for _ in range(10):  # retry in the rare case of a code collision
        with get_db() as db:
            row = db.execute(
                "SELECT short_code FROM urls WHERE original_url = ?",
                (original_url,),  # ? placeholders prevent SQL injection
            ).fetchone()
            if row:
                return row["short_code"], False

            code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
            try:
                db.execute(
                    "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
                    (original_url, code),
                )
                return code, True
            except sqlite3.IntegrityError:
                continue  # code or URL already saved, so check again
    raise RuntimeError("Could not generate a unique short code.")


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/shorten")
def shorten():
    data = request.get_json(silent=True)  # None if the JSON is bad
    if not isinstance(data, dict) or not isinstance(data.get("url"), str):
        return jsonify(error='Send JSON like {"url": "https://example.com"}'), 400

    original_url = data["url"].strip()
    error = validate_url(original_url)
    if error:
        return jsonify(error=error), 400
    if urlsplit(original_url).netloc.lower() == request.host.lower():
        return jsonify(error="This link already points to this shortener."), 400

    code, created = get_or_create_code(original_url)
    return jsonify(
        original_url=original_url,
        short_code=code,
        short_url=url_for("follow", short_code=code, _external=True),
        message="Short URL created." if created else "This URL was already shortened.",
    ), 201 if created else 200


@app.get("/history")
def history():
    with get_db() as db:
        rows = db.execute("SELECT * FROM urls ORDER BY id DESC LIMIT 100").fetchall()
    return render_template("history.html", urls=rows)


@app.get("/<short_code>")
def follow(short_code):
    with get_db() as db:
        row = db.execute(
            "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
        ).fetchone()
    if row is None:
        return render_template("404.html"), 404
    return redirect(row["original_url"], code=302)


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
