import os
import secrets
from datetime import timedelta

from flask import (
    Flask, render_template, redirect,
    url_for, session, request, abort
)
from dotenv import load_dotenv
from database import get_db, initialize_db
from notifications import notify_roommate

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.getenv("PRODUCTION", "false") == "true"
    ),
    PERMANENT_SESSION_LIFETIME=timedelta(days=90)
)

ACCESS_KEY = os.environ["ACCESS_KEY"]

roommates = [
    "Gordan", "Edin", "Andy",
    "Tony", "Aiden", "Juan"
]

initialize_db()


@app.route("/access/<key>")
def access(key):
    if not secrets.compare_digest(key, ACCESS_KEY):
        abort(403)

    session.clear()
    session["authorized"] = True
    session["csrf_token"] = secrets.token_hex(32)
    session.permanent = True

    return redirect(url_for("home"))


@app.before_request
def protect_website():
    if request.endpoint == "access":
        return

    if not session.get("authorized"):
        return "Please use your private household link.", 403

    if request.method == "POST":
        submitted = request.form.get("csrf_token", "")
        expected = session.get("csrf_token", "")

        if not expected or not secrets.compare_digest(
            submitted, expected
        ):
            abort(403)


@app.route("/")
def home():
    with get_db() as conn:
        state = conn.execute(
            "SELECT * FROM rotation WHERE id = 1"
        ).fetchone()

    current_index = state["current_index"]

    return render_template(
        "index.html",
        roommates=roommates,
        current=roommates[current_index],
        current_index=current_index,
        is_full=state["is_full"]
    )


@app.route("/full", methods=["POST"])
def report_full():
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")

        state = conn.execute(
            "SELECT * FROM rotation WHERE id = 1"
        ).fetchone()

        if not state["is_full"]:
            name = roommates[state["current_index"]]

            try:
                notify_roommate(name)
            except Exception:
                app.logger.exception("Email failed")
                return "Email failed. Please try again.", 502

            conn.execute(
                "UPDATE rotation SET is_full = 1 WHERE id = 1"
            )

    return redirect(url_for("home"))


@app.route("/done", methods=["POST"])
def trash_done():
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE")

        state = conn.execute(
            "SELECT * FROM rotation WHERE id = 1"
        ).fetchone()

        if state["is_full"]:
            next_index = (
                state["current_index"] + 1
            ) % len(roommates)

            conn.execute("""
                UPDATE rotation
                SET current_index = ?, is_full = 0
                WHERE id = 1
            """, (next_index,))

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(port=5001, debug=True)