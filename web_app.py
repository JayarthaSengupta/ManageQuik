import os
import secrets
from datetime import datetime
from functools import wraps
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from flask import (
    Flask, flash, redirect, render_template, request, session, url_for
)

from database import get_connection, load_members, add_member
from game_data import load_game_data, add_game_record, save_game_data

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = Path(os.getenv("GAME_DATA_DIR", str(BASE_DIR / "data")))
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "outset"),
}
GAME_FILES = {
    "Valorant": DATA_DIR / "ValorantData.csv",
    "CS:GO": DATA_DIR / "CSGOData.csv",
    "BGMI": DATA_DIR / "BGMIData.csv",
}
GAMES = list(GAME_FILES.keys())

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or "change-this-development-secret"


def db_connection():
    return get_connection(DB_CONFIG)


def current_role():
    return session.get("user", {}).get("designation")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user"):
                return redirect(url_for("login"))
            if current_role() not in roles:
                flash("You do not have permission to access that page.", "error")
                return redirect(url_for("dashboard"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.context_processor
def inject_template_values():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(24)
    return {"csrf_token": session["_csrf_token"], "current_user": session.get("user")}


@app.before_request
def protect_post_requests():
    if request.method == "POST":
        expected = session.get("_csrf_token")
        supplied = request.form.get("csrf_token")
        if not expected or not supplied or not secrets.compare_digest(expected, supplied):
            return "Invalid or missing form token. Reload the page and try again.", 400


def fetch_member_rows():
    connection = db_connection()
    try:
        members = load_members(connection)
        if members.empty:
            return []
        rows = members.fillna("").to_dict(orient="records")
        for row in rows:
            for key, value in list(row.items()):
                if hasattr(value, "isoformat"):
                    row[key] = value.isoformat()
                else:
                    row[key] = str(value) if value is not None else ""
        return rows
    finally:
        connection.close()


def find_user(username, user_id):
    if not user_id.isdigit() or len(user_id) != 6:
        return None, "User ID must contain exactly six digits."
    members = fetch_member_rows()
    matches = [
        member for member in members
        if str(member.get("username", "")).strip().lower() == username.strip().lower()
    ]
    if not matches:
        return None, "Username or user ID is incorrect."
    for member in matches:
        if str(member.get("user_id", "")).strip() == user_id:
            role = str(member.get("designation", "")).strip()
            if role not in {"Manager", "IGL", "Gamer"}:
                return None, "This account has an unrecognized designation."
            return {
                "name": str(member.get("name", "")),
                "username": str(member.get("username", "")),
                "user_id": user_id,
                "designation": role,
                "game_name": str(member.get("game_name", "")).strip(),
            }, None
    return None, "Username or user ID is incorrect."


def allowed_game(game_name):
    user = session["user"]
    if game_name not in GAME_FILES:
        return False
    if user["designation"] == "Manager":
        return True
    return user["game_name"] == game_name


@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        user_id = request.form.get("user_id", "").strip()
        if not username:
            flash("Enter your username.", "error")
        else:
            user, error = find_user(username, user_id)
            if error:
                flash(error, "error")
            else:
                session.clear()
                session["user"] = user
                session["_csrf_token"] = secrets.token_urlsafe(24)
                return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    user = session["user"]
    if user["designation"] in {"IGL", "Gamer"}:
        if user["game_name"] not in GAME_FILES:
            flash("Your account has an invalid game assignment.", "error")
            return render_template("dashboard.html", games=[], assigned_game=None)
        return redirect(url_for("game_view", game_name=user["game_name"]))
    return render_template("dashboard.html", games=GAMES, assigned_game=None)


@app.route("/game/<game_name>")
@login_required
def game_view(game_name):
    if not allowed_game(game_name):
        flash("You are not authorized to access this game's data.", "error")
        return redirect(url_for("dashboard"))
    try:
        dataframe = load_game_data(game_name, GAME_FILES)
        records = dataframe.fillna("").to_dict(orient="records")
        return render_template(
            "game.html",
            game_name=game_name,
            records=records,
            can_edit=current_role() in {"Manager", "IGL"},
        )
    except Exception as error:
        flash(f"Could not load {game_name} data: {error}", "error")
        return redirect(url_for("dashboard"))


@app.route("/game/<game_name>/add", methods=["POST"])
@login_required
@roles_required("Manager", "IGL")
def add_record(game_name):
    if not allowed_game(game_name):
        flash("You are not authorized to edit this game's data.", "error")
        return redirect(url_for("dashboard"))
    try:
        date_value = request.form.get("date", "").strip()
        datetime.strptime(date_value, "%d-%m-%Y")
        values = {}
        for field in ("games_won", "games_lost", "rounds_won", "rounds_lost"):
            number = int(request.form.get(field, ""))
            if number < 0:
                raise ValueError("Statistics cannot be negative.")
            values[field] = number

        dataframe = load_game_data(game_name, GAME_FILES)
        dataframe = add_game_record(
            dataframe,
            date_value,
            values["games_won"],
            values["games_lost"],
            values["rounds_won"],
            values["rounds_lost"],
        )
        save_game_data(dataframe, game_name, GAME_FILES)
        flash("Performance record added and saved.", "success")
    except ValueError as error:
        flash(f"Invalid record: {error}", "error")
    except Exception as error:
        flash(f"Could not save the record: {error}", "error")
    return redirect(url_for("game_view", game_name=game_name))


@app.route("/members")
@login_required
@roles_required("Manager")
def members():
    try:
        rows = fetch_member_rows()
        columns = list(rows[0].keys()) if rows else []
        return render_template("members.html", members=rows, columns=columns, games=GAMES)
    except Exception as error:
        flash(f"Could not load member database: {error}", "error")
        return render_template("members.html", members=[], columns=[], games=GAMES)


@app.route("/members/add", methods=["POST"])
@login_required
@roles_required("Manager")
def create_member():
    name = request.form.get("name", "").strip()
    designation = request.form.get("designation", "").strip()
    dob = request.form.get("dob", "").strip()
    username = request.form.get("username", "").strip()
    user_id = request.form.get("user_id", "").strip()
    game_name = request.form.get("game_name", "").strip()

    try:
        if not all([name, designation, dob, username, user_id, game_name]):
            raise ValueError("All fields are required.")
        if designation not in {"Manager", "IGL", "Gamer"}:
            raise ValueError("Select a valid designation.")
        if game_name not in GAME_FILES:
            raise ValueError("Select a valid game.")
        if not user_id.isdigit() or len(user_id) != 6:
            raise ValueError("User ID must contain exactly six digits.")
        datetime.strptime(dob, "%Y-%m-%d")

        existing = fetch_member_rows()
        if any(str(row.get("username", "")).lower() == username.lower() for row in existing):
            raise ValueError("That username is already taken.")
        if any(str(row.get("user_id", "")) == user_id for row in existing):
            raise ValueError("That user ID is already taken.")

        connection = db_connection()
        try:
            add_member(connection, name, designation, dob, username, int(user_id), game_name)
        finally:
            connection.close()
        flash("Member added successfully.", "success")
    except ValueError as error:
        flash(str(error), "error")
    except Exception as error:
        flash(f"Could not add member: {error}", "error")
    return redirect(url_for("members"))


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)
