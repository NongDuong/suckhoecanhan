"""Định nghĩa cơ sở dữ liệu (DB schema) bằng SQLAlchemy ORM."""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from . import db


class User(db.Model):
    """Tài khoản người dùng (bệnh nhân / bác sĩ)."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="patient")  # patient | doctor
    full_name = db.Column(db.String(120))
    email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship("HealthProfile", backref="user", uselist=False,
                              cascade="all, delete-orphan")
    records = db.relationship("HealthRecord", backref="user", lazy=True,
                              cascade="all, delete-orphan",
                              order_by="HealthRecord.recorded_at")
    assessments = db.relationship("RiskAssessment", backref="user", lazy=True,
                                  cascade="all, delete-orphan")

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class HealthProfile(db.Model):
    """Hồ sơ sức khỏe cá nhân (1-1 với User)."""
    __tablename__ = "health_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))  # male | female | other
    blood_type = db.Column(db.String(5))
    height_cm = db.Column(db.Float)
    chronic_diseases = db.Column(db.Text)
    allergies = db.Column(db.Text)
    medications = db.Column(db.Text)
    is_smoker = db.Column(db.Boolean, default=False)
    family_history = db.Column(db.Text)

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = datetime.utcnow().date()
        d = self.date_of_birth
        return today.year - d.year - ((today.month, today.day) < (d.month, d.day))


class HealthRecord(db.Model):
    """Bản ghi chỉ số sinh tồn theo thời gian (1-n với User)."""
    __tablename__ = "health_records"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
    weight_kg = db.Column(db.Float)
    height_cm = db.Column(db.Float)
    systolic = db.Column(db.Integer)
    diastolic = db.Column(db.Integer)
    heart_rate = db.Column(db.Integer)
    glucose = db.Column(db.Float)
    cholesterol = db.Column(db.Float)
    temperature = db.Column(db.Float)
    spo2 = db.Column(db.Integer)
    note = db.Column(db.Text)

    assessment = db.relationship("RiskAssessment", backref="record", uselist=False,
                                 cascade="all, delete-orphan")

    @property
    def bmi(self):
        h = self.height_cm
        if h and self.weight_kg:
            m = h / 100.0
            return round(self.weight_kg / (m * m), 1)
        return None


class RiskAssessment(db.Model):
    """Kết quả đánh giá rủi ro do AI Engine sinh ra (gắn 1 HealthRecord)."""
    __tablename__ = "risk_assessments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    record_id = db.Column(db.Integer, db.ForeignKey("health_records.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    overall_level = db.Column(db.String(10))   # normal | low | medium | high
    overall_score = db.Column(db.Integer)      # 0-100
    details_json = db.Column(db.Text)          # chi tiết điểm từng nhóm bệnh

    alerts = db.relationship("Alert", backref="assessment", lazy=True,
                             cascade="all, delete-orphan")


class Alert(db.Model):
    """Cảnh báo cụ thể trong một lần đánh giá."""
    __tablename__ = "alerts"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("risk_assessments.id"))
    category = db.Column(db.String(40))
    severity = db.Column(db.String(10))  # low | medium | high
    message = db.Column(db.Text)
    recommendation = db.Column(db.Text)
