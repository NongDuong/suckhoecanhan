"""Blueprint xác thực: đăng ký, đăng nhập, đăng xuất."""
from functools import wraps
from flask import (Blueprint, render_template, request, redirect, url_for,
                   session, flash)
from . import db
from .models import User, HealthProfile

auth_bp = Blueprint("auth", __name__)


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Vui lòng đăng nhập.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return wrapper


def doctor_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "doctor":
            flash("Chỉ bác sĩ mới truy cập được mục này.", "danger")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)
    return wrapper


def current_user():
    uid = session.get("user_id")
    return User.query.get(uid) if uid else None


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        full_name = request.form.get("full_name", "").strip()
        role = request.form.get("role", "patient")

        if User.query.filter_by(username=username).first():
            flash("Tên đăng nhập đã tồn tại.", "danger")
            return redirect(url_for("auth.register"))

        user = User(username=username, full_name=full_name, role=role,
                    email=request.form.get("email", "").strip())
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        db.session.add(HealthProfile(user_id=user.id))
        db.session.commit()
        flash("Đăng ký thành công, mời đăng nhập.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            session["role"] = user.role
            session["full_name"] = user.full_name or user.username
            flash("Đăng nhập thành công.", "success")
            return redirect(url_for("main.dashboard"))
        flash("Sai tên đăng nhập hoặc mật khẩu.", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Đã đăng xuất.", "info")
    return redirect(url_for("auth.login"))
