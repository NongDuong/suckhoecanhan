"""
Tạo dữ liệu mẫu để demo: 2 tài khoản (bệnh nhân, bác sĩ) + chuỗi bản ghi
chỉ số có xu hướng xấu dần để minh họa AI cảnh báo rủi ro.
Chạy:  python seed_data.py
"""
from datetime import datetime, timedelta, date
from app import create_app, db
from app.models import User, HealthProfile, HealthRecord
from app.routes import run_assessment

app = create_app()


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # --- Bác sĩ ---
        doctor = User(username="bacsi", role="doctor",
                      full_name="BS. Nguyễn Văn An", email="bacsi@phr.vn")
        doctor.set_password("123456")
        db.session.add(doctor)
        db.session.add(HealthProfile(user=doctor))

        # --- Bệnh nhân ---
        pt = User(username="benhnhan", role="patient",
                  full_name="Trần Thị Bình", email="binh@phr.vn")
        pt.set_password("123456")
        db.session.add(pt)
        db.session.flush()
        db.session.add(HealthProfile(
            user_id=pt.id, date_of_birth=date(1965, 5, 20), gender="female",
            blood_type="O", height_cm=158, is_smoker=True,
            chronic_diseases="Rối loạn lipid máu",
            family_history="Bố bị tiểu đường type 2"))
        db.session.commit()

        # chuỗi 6 bản ghi: chỉ số xấu dần (huyết áp, đường huyết tăng)
        samples = [
            # weight, sys, dia, hr, glucose, chol, temp, spo2
            (60, 118, 76, 72, 92,  185, 36.7, 98),
            (61, 125, 80, 75, 99,  198, 36.6, 98),
            (62, 132, 84, 78, 108, 210, 36.8, 97),
            (63, 138, 88, 82, 119, 225, 36.7, 97),
            (64, 145, 92, 86, 128, 238, 36.9, 96),
            (65, 152, 96, 90, 140, 250, 37.0, 95),
        ]
        base = datetime.utcnow() - timedelta(days=len(samples) * 10)
        for i, (w, s, d, hr, g, c, t, sp) in enumerate(samples):
            rec = HealthRecord(
                user_id=pt.id, recorded_at=base + timedelta(days=i * 10),
                weight_kg=w, height_cm=158, systolic=s, diastolic=d,
                heart_rate=hr, glucose=g, cholesterol=c, temperature=t, spo2=sp)
            db.session.add(rec)
            db.session.commit()
            run_assessment(pt, rec)

        print("Da tao du lieu mau thanh cong.")
        print("  Benh nhan: benhnhan / 123456")
        print("  Bac si   : bacsi    / 123456")


if __name__ == "__main__":
    seed()
