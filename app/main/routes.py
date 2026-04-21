from flask import Blueprint, jsonify, redirect, render_template, url_for
from flask_login import current_user

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("todos.list_todos"))
    return render_template("index.html")


@main_bp.route("/health")
def health():
    return jsonify(status="ok"), 200
