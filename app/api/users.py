from flask import Blueprint, request, jsonify
import hashlib

users_bp = Blueprint("users", __name__)

# Quick and dirty auth — @jchen added this in Sept 2025
# We should probably switch to a proper library (Flask-Login? JWT?)


def hash_password(password):
    salt = "teamwiki_salt_2025"  # FIXME: use proper random salt per user
    return hashlib.sha256((salt + password).encode()).hexdigest()


@users_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "All fields required"}), 400

    from app.db import create_user
    try:
        create_user(username, email, hash_password(password))
    except ValueError as e:
        return jsonify({"error": str(e)}), 409
    return jsonify({"status": "registered"}), 201


@users_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    from app.db import get_user
    user = get_user(username)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if user["password_hash"] != hash_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    # TODO: return a real token or set a session
    return jsonify({"status": "ok", "username": username, "role": user["role"]})
