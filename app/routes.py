"""Blueprint nghiệp vụ chính: dashboard, hồ sơ, bản ghi, phân tích AI, bác sĩ."""
import json
from datetime import datetime
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, session)
from . import db
from .models import User, HealthProfile, HealthRecord, RiskAssessment, Alert
from .auth import login_required, doctor_required, current_user
from . import ai_engine
from . import gemini

main_bp = Blueprint("main", __name__)


def _f(name):
    """Đọc giá trị số từ form, trả None nếu trống."""
    v = request.form.get(name, "").strip()
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _i(name):
    v = _f(name)
    return int(v) if v is not None else None


def run_assessment(user, record):
    """Chạy AI Engine cho 1 bản ghi và lưu kết quả vào DB."""
    result = ai_engine.analyze(record, user.profile)

    # xóa đánh giá cũ của bản ghi (nếu có) để cập nhật lại
    if record.assessment:
        db.session.delete(record.assessment)
        db.session.flush()

    assessment = RiskAssessment(
        user_id=user.id, record_id=record.id,
        overall_level=result["overall_level"],
        overall_score=result["overall_score"],
        details_json=json.dumps({
            "risk_groups": result["risk_groups"],
            "classifications": {k: list(v) for k, v in
                                result["classifications"].items()},
        }, ensure_ascii=False),
    )
    db.session.add(assessment)
    db.session.flush()
    for a in result["alerts"]:
        db.session.add(Alert(assessment_id=assessment.id, **a))
    db.session.commit()
    return result


# --------------------------------------------------------------------------
@main_bp.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    if user.role == "doctor":
        return redirect(url_for("main.patients"))

    records = sorted(user.records, key=lambda r: r.recorded_at)
    latest = records[-1] if records else None
    result = ai_engine.analyze(latest, user.profile) if latest else None

    # dữ liệu cho biểu đồ
    chart = {
        "labels": [r.recorded_at.strftime("%d/%m") for r in records],
        "systolic": [r.systolic for r in records],
        "diastolic": [r.diastolic for r in records],
        "glucose": [r.glucose for r in records],
        "bmi": [r.bmi for r in records],
    }
    return render_template("dashboard.html", user=user, latest=latest,
                           result=result, chart=chart,
                           LEVEL_VI=ai_engine.LEVEL_VI,
                           LEVEL_COLOR=ai_engine.LEVEL_COLOR)


@main_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = current_user()
    p = user.profile or HealthProfile(user_id=user.id)
    if not user.profile:
        db.session.add(p)
        db.session.commit()

    if request.method == "POST":
        user.full_name = request.form.get("full_name", user.full_name)
        user.email = request.form.get("email", user.email)
        dob = request.form.get("date_of_birth", "").strip()
        p.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date() if dob else None
        p.gender = request.form.get("gender")
        p.blood_type = request.form.get("blood_type")
        p.height_cm = _f("height_cm")
        p.chronic_diseases = request.form.get("chronic_diseases")
        p.allergies = request.form.get("allergies")
        p.medications = request.form.get("medications")
        p.family_history = request.form.get("family_history")
        p.is_smoker = request.form.get("is_smoker") == "on"
        db.session.commit()
        session["full_name"] = user.full_name or user.username
        flash("Đã lưu hồ sơ.", "success")
        return redirect(url_for("main.profile"))

    return render_template("profile.html", user=user, p=p)


@main_bp.route("/records")
@login_required
def records():
    user = current_user()
    recs = sorted(user.records, key=lambda r: r.recorded_at, reverse=True)
    return render_template("records.html", user=user, records=recs)


@main_bp.route("/records/new", methods=["GET", "POST"])
@login_required
def record_new():
    user = current_user()
    if request.method == "POST":
        rec = HealthRecord(
            user_id=user.id,
            recorded_at=datetime.utcnow(),
            weight_kg=_f("weight_kg"),
            height_cm=_f("height_cm") or (user.profile.height_cm if user.profile else None),
            systolic=_i("systolic"),
            diastolic=_i("diastolic"),
            heart_rate=_i("heart_rate"),
            glucose=_f("glucose"),
            cholesterol=_f("cholesterol"),
            temperature=_f("temperature"),
            spo2=_i("spo2"),
            note=request.form.get("note"),
        )
        db.session.add(rec)
        db.session.commit()
        run_assessment(user, rec)
        flash("Đã lưu bản ghi và phân tích rủi ro.", "success")
        return redirect(url_for("main.record_detail", rid=rec.id))
    return render_template("record_form.html", user=user, rec=None)


@main_bp.route("/records/<int:rid>")
@login_required
def record_detail(rid):
    user = current_user()
    rec = HealthRecord.query.get_or_404(rid)
    # bác sĩ xem được mọi bản ghi; bệnh nhân chỉ xem của mình
    if user.role != "doctor" and rec.user_id != user.id:
        flash("Không có quyền truy cập.", "danger")
        return redirect(url_for("main.records"))
    owner = User.query.get(rec.user_id)
    result = ai_engine.analyze(rec, owner.profile)
    return render_template("record_detail.html", rec=rec, result=result,
                           owner=owner, diagnosis=None,
                           gemini_ready=gemini.is_configured(),
                           LEVEL_VI=ai_engine.LEVEL_VI,
                           LEVEL_COLOR=ai_engine.LEVEL_COLOR)


@main_bp.route("/records/<int:rid>/diagnose", methods=["POST"])
@login_required
def record_diagnose(rid):
    """Gọi Gemini sinh chẩn đoán sơ bộ cho bản ghi rồi hiển thị lại trang."""
    user = current_user()
    rec = HealthRecord.query.get_or_404(rid)
    if user.role != "doctor" and rec.user_id != user.id:
        flash("Không có quyền truy cập.", "danger")
        return redirect(url_for("main.records"))
    owner = User.query.get(rec.user_id)
    result = ai_engine.analyze(rec, owner.profile)
    diagnosis = gemini.diagnose(rec, owner.profile, result)
    return render_template("record_detail.html", rec=rec, result=result,
                           owner=owner, diagnosis=diagnosis,
                           gemini_ready=gemini.is_configured(),
                           LEVEL_VI=ai_engine.LEVEL_VI,
                           LEVEL_COLOR=ai_engine.LEVEL_COLOR)


@main_bp.route("/records/<int:rid>/delete", methods=["POST"])
@login_required
def record_delete(rid):
    user = current_user()
    rec = HealthRecord.query.get_or_404(rid)
    if rec.user_id != user.id:
        flash("Không có quyền xóa.", "danger")
        return redirect(url_for("main.records"))
    db.session.delete(rec)
    db.session.commit()
    flash("Đã xóa bản ghi.", "info")
    return redirect(url_for("main.records"))


# --------------------------- PHÍA BÁC SĨ ----------------------------------
@main_bp.route("/patients")
@login_required
@doctor_required
def patients():
    patients = User.query.filter_by(role="patient").all()
    rows = []
    for pt in patients:
        recs = sorted(pt.records, key=lambda r: r.recorded_at)
        latest = recs[-1] if recs else None
        result = ai_engine.analyze(latest, pt.profile) if latest else None
        rows.append({"user": pt, "latest": latest, "result": result,
                     "count": len(recs)})
    return render_template("patients.html", rows=rows,
                           LEVEL_VI=ai_engine.LEVEL_VI,
                           LEVEL_COLOR=ai_engine.LEVEL_COLOR)


@main_bp.route("/patients/<int:uid>")
@login_required
@doctor_required
def patient_detail(uid):
    pt = User.query.get_or_404(uid)
    recs = sorted(pt.records, key=lambda r: r.recorded_at, reverse=True)
    latest = recs[0] if recs else None
    result = ai_engine.analyze(latest, pt.profile) if latest else None
    return render_template("patient_detail.html", pt=pt, records=recs,
                           latest=latest, result=result,
                           LEVEL_VI=ai_engine.LEVEL_VI,
                           LEVEL_COLOR=ai_engine.LEVEL_COLOR)


def _apply_profile(p, form):
    """Đổ dữ liệu form vào HealthProfile."""
    dob = form.get("date_of_birth", "").strip()
    p.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date() if dob else None
    p.gender = form.get("gender") or None
    p.blood_type = form.get("blood_type") or None
    p.height_cm = float(form["height_cm"]) if form.get("height_cm", "").strip() else None
    p.chronic_diseases = form.get("chronic_diseases") or None
    p.allergies = form.get("allergies") or None
    p.medications = form.get("medications") or None
    p.family_history = form.get("family_history") or None
    p.is_smoker = form.get("is_smoker") == "on"


@main_bp.route("/patients/new", methods=["GET", "POST"])
@login_required
@doctor_required
def patient_new():
    if request.method == "POST":
        username = request.form["username"].strip()
        if User.query.filter_by(username=username).first():
            flash("Tên đăng nhập đã tồn tại.", "danger")
            return redirect(url_for("main.patient_new"))
        u = User(username=username, role="patient",
                 full_name=request.form.get("full_name", "").strip(),
                 email=request.form.get("email", "").strip())
        u.set_password(request.form.get("password") or "123456")
        db.session.add(u)
        db.session.flush()
        p = HealthProfile(user_id=u.id)
        _apply_profile(p, request.form)
        db.session.add(p)
        db.session.commit()
        flash("Đã thêm bệnh nhân mới.", "success")
        return redirect(url_for("main.patient_detail", uid=u.id))
    return render_template("patient_form.html", pt=None, p=None)


@main_bp.route("/patients/<int:uid>/edit", methods=["GET", "POST"])
@login_required
@doctor_required
def patient_edit(uid):
    pt = User.query.get_or_404(uid)
    p = pt.profile or HealthProfile(user_id=pt.id)
    if not pt.profile:
        db.session.add(p)
        db.session.commit()
    if request.method == "POST":
        pt.full_name = request.form.get("full_name", pt.full_name).strip()
        pt.email = request.form.get("email", pt.email).strip()
        pw = request.form.get("password", "").strip()
        if pw:
            pt.set_password(pw)
        _apply_profile(p, request.form)
        db.session.commit()
        flash("Đã cập nhật thông tin bệnh nhân.", "success")
        return redirect(url_for("main.patient_detail", uid=pt.id))
    return render_template("patient_form.html", pt=pt, p=p)


@main_bp.route("/patients/<int:uid>/delete", methods=["POST"])
@login_required
@doctor_required
def patient_delete(uid):
    pt = User.query.get_or_404(uid)
    if pt.role != "patient":
        flash("Chỉ xóa được tài khoản bệnh nhân.", "danger")
        return redirect(url_for("main.patients"))
    db.session.delete(pt)
    db.session.commit()
    flash("Đã xóa bệnh nhân và toàn bộ dữ liệu liên quan.", "info")
    return redirect(url_for("main.patients"))
