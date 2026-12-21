import logging
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

MAX_FAILURES = 3
BLOCK_SECONDS = 30
WINDOW_SECONDS = 60


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        PASSWORD_HASH=os.getenv("DEMO_PASSWORD_HASH"),
        DATABASE="loginshield.db",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=15),
        MAX_CONTENT_LENGTH=8192,
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"] or not app.config["PASSWORD_HASH"]:
        raise RuntimeError("Set SECRET_KEY and DEMO_PASSWORD_HASH first.")

    app.logger.setLevel(logging.INFO)

    def connect():
        return sqlite3.connect(app.config["DATABASE"])

    # Create the tables if they do not already exist.
    with closing(connect()) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS attempts (
                ip TEXT PRIMARY KEY,
                failures INTEGER,
                last_failure REAL,
                blocked_until REAL
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                event TEXT,
                ip TEXT
            );
        """)

    def log_event(db, event, ip):
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        db.execute("INSERT INTO events (created_at, event, ip) VALUES (?, ?, ?)",
                   (stamp, event, ip))
        app.logger.info("Security event: %s", event)

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    def check_csrf():
        token = session.get("csrf")
        submitted = request.form.get("csrf", "")
        if not token or not secrets.compare_digest(token.encode(), submitted.encode()):
            abort(400)

    @app.route("/", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            if session.get("user"):
                return redirect(url_for("dashboard"))
            return render_template("login.html", csrf=csrf_token())

        check_csrf()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password or len(username) > 64 or len(password) > 128:
            return render_template("login.html", csrf=csrf_token(),
                                   message="Enter a valid username and password."), 400

        ip = request.remote_addr or "unknown"
        now = time.time()
        with closing(connect()) as db:
            # Keep reading/updating the failed-login count in one transaction.
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT failures, last_failure, blocked_until FROM attempts WHERE ip = ?",
                (ip,)).fetchone()
            if row and row[2] > now:
                log_event(db, "Blocked attempt", ip)
                db.commit()
                return render_template("login.html", csrf=csrf_token(),
                                       message="Temporarily blocked. Try again shortly."), 429

            failures = 0
            if row and not row[2] and now - row[1] <= WINDOW_SECONDS:
                failures = row[0]

            # Demo account: only admin can log in. Compare with a salted hash.
            password_ok = check_password_hash(app.config["PASSWORD_HASH"], password)
            if username == "admin" and password_ok:
                db.execute("DELETE FROM attempts WHERE ip = ?", (ip,))
                log_event(db, "Successful login", ip)
                db.commit()
                session.clear()
                session["user"] = username
                session.permanent = True
                return redirect(url_for("dashboard"))

            failures += 1
            blocked_until = now + BLOCK_SECONDS if failures >= MAX_FAILURES else 0
            db.execute("""
                INSERT OR REPLACE INTO attempts (ip, failures, last_failure, blocked_until)
                VALUES (?, ?, ?, ?)
            """, (ip, failures, now, blocked_until))
            log_event(db, "Failed login", ip)
            if blocked_until:
                log_event(db, "Temporary block started", ip)
            db.commit()

        if blocked_until:
            return render_template("login.html", csrf=csrf_token(),
                                   message="Too many failed logins. Blocked for 30 seconds."), 429
        return render_template("login.html", csrf=csrf_token(),
                               message="Invalid username or password."), 401

    @app.get("/dashboard")
    def dashboard():
        if not session.get("user"):
            return redirect(url_for("login"))
        with closing(connect()) as db:
            events = db.execute(
                "SELECT created_at, event, ip FROM events ORDER BY id DESC LIMIT 20"
            ).fetchall()
        return render_template("dashboard.html", events=events, csrf=csrf_token())

    @app.post("/logout")
    def logout():
        check_csrf()
        session.clear()
        return redirect(url_for("login"))

    @app.after_request
    def security_headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return app


if __name__ == "__main__":
    # Classroom development server; never expose this directly to the internet.
    create_app().run(host="0.0.0.0", port=5000)
