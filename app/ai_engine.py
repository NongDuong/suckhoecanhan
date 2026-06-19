"""
AI ENGINE - Lớp phân tích chỉ số & cảnh báo rủi ro sức khỏe.

Cách tiếp cận: Rule-based + Scoring (luật y khoa + chấm điểm), GIẢI THÍCH ĐƯỢC.
Ngưỡng tham chiếu theo WHO (BMI), AHA (huyết áp), ADA (đường huyết).

Hàm chính:  analyze(record, profile) -> dict kết quả phân tích.
Kiến trúc tách lớp: có thể thay bằng mô hình ML hoặc gọi LLM mà không sửa nơi gọi.
"""

# ---------------------------------------------------------------------------
# 1) PHÂN LOẠI TỪNG CHỈ SỐ THEO NGƯỠNG Y KHOA
# ---------------------------------------------------------------------------

def classify_bmi(bmi):
    if bmi is None:
        return None
    if bmi < 18.5:
        return ("Thiếu cân", "low", bmi)
    if bmi < 25:
        return ("Bình thường", "normal", bmi)
    if bmi < 30:
        return ("Thừa cân", "medium", bmi)
    return ("Béo phì", "high", bmi)


def classify_blood_pressure(sys, dia):
    if sys is None or dia is None:
        return None
    if sys >= 180 or dia >= 120:
        return ("Cơn tăng huyết áp cấp", "high", f"{sys}/{dia}")
    if sys >= 140 or dia >= 90:
        return ("Tăng huyết áp độ 2", "high", f"{sys}/{dia}")
    if sys >= 130 or dia >= 80:
        return ("Tăng huyết áp độ 1", "medium", f"{sys}/{dia}")
    if sys >= 120:
        return ("Huyết áp hơi cao", "low", f"{sys}/{dia}")
    return ("Bình thường", "normal", f"{sys}/{dia}")


def classify_glucose(g):
    if g is None:
        return None
    if g >= 126:
        return ("Tiểu đường", "high", g)
    if g >= 100:
        return ("Tiền tiểu đường", "medium", g)
    return ("Bình thường", "normal", g)


def classify_cholesterol(c):
    if c is None:
        return None
    if c >= 240:
        return ("Cao", "high", c)
    if c >= 200:
        return ("Ranh giới cao", "medium", c)
    return ("Bình thường", "normal", c)


def classify_heart_rate(hr):
    if hr is None:
        return None
    if hr > 100:
        return ("Nhịp tim nhanh", "medium", hr)
    if hr < 60:
        return ("Nhịp tim chậm", "low", hr)
    return ("Bình thường", "normal", hr)


def classify_spo2(s):
    if s is None:
        return None
    if s < 90:
        return ("Giảm oxy máu nguy hiểm", "high", s)
    if s < 95:
        return ("SpO2 thấp", "medium", s)
    return ("Bình thường", "normal", s)


def classify_temperature(t):
    if t is None:
        return None
    if t >= 39:
        return ("Sốt cao", "high", t)
    if t >= 38:
        return ("Sốt", "medium", t)
    if t < 35:
        return ("Hạ thân nhiệt", "medium", t)
    return ("Bình thường", "normal", t)


# ánh xạ mức -> điểm cộng
_SEVERITY_POINTS = {"normal": 0, "low": 10, "medium": 25, "high": 45}


def _level_from_score(score):
    if score >= 75:
        return "high"
    if score >= 50:
        return "medium"
    if score >= 25:
        return "low"
    return "normal"


def _cap(x):
    return max(0, min(100, x))


# ---------------------------------------------------------------------------
# 2) HÀM PHÂN TÍCH CHÍNH
# ---------------------------------------------------------------------------

def analyze(record, profile=None):
    """
    Phân tích 1 bản ghi chỉ số.
    Trả về dict:
      {
        'classifications': {chỉ_số: {label, level, value}},
        'risk_groups': {tim_mạch/tiểu_đường/tăng_huyết_áp: {score, level}},
        'overall_level', 'overall_score',
        'alerts': [{category, severity, message, recommendation}]
      }
    """
    bmi = record.bmi
    age = profile.age if profile and profile.age else None
    is_smoker = bool(profile.is_smoker) if profile else False

    cls = {
        "BMI": classify_bmi(bmi),
        "Huyết áp": classify_blood_pressure(record.systolic, record.diastolic),
        "Đường huyết": classify_glucose(record.glucose),
        "Cholesterol": classify_cholesterol(record.cholesterol),
        "Nhịp tim": classify_heart_rate(record.heart_rate),
        "SpO2": classify_spo2(record.spo2),
        "Nhiệt độ": classify_temperature(record.temperature),
    }
    cls = {k: v for k, v in cls.items() if v is not None}

    alerts = []

    def add_alert(cat, sev, msg, rec):
        if sev != "normal":
            alerts.append({"category": cat, "severity": sev,
                           "message": msg, "recommendation": rec})

    # ----- Sinh cảnh báo theo từng chỉ số -----
    if "BMI" in cls:
        label, sev, val = cls["BMI"]
        if sev != "normal":
            rec = ("Tăng cường dinh dưỡng hợp lý." if label == "Thiếu cân"
                   else "Điều chỉnh chế độ ăn, tăng vận động, kiểm soát cân nặng.")
            add_alert("BMI", sev, f"BMI = {val} ({label}).", rec)

    if "Huyết áp" in cls:
        label, sev, val = cls["Huyết áp"]
        if sev == "high":
            rec = "Khám tim mạch ngay, theo dõi huyết áp hằng ngày, giảm muối."
        else:
            rec = "Giảm muối, hạn chế rượu bia, theo dõi huyết áp định kỳ."
        add_alert("Huyết áp", sev, f"Huyết áp {val} mmHg ({label}).", rec)

    if "Đường huyết" in cls:
        label, sev, val = cls["Đường huyết"]
        rec = ("Khám nội tiết, xét nghiệm HbA1c, kiểm soát đường bột."
               if sev == "high" else
               "Hạn chế đường/tinh bột nhanh, tăng vận động, tái kiểm tra.")
        add_alert("Đường huyết", sev, f"Đường huyết {val} mg/dL ({label}).", rec)

    if "Cholesterol" in cls:
        label, sev, val = cls["Cholesterol"]
        add_alert("Cholesterol", sev, f"Cholesterol {val} mg/dL ({label}).",
                  "Giảm mỡ động vật, tăng rau xanh, vận động đều, xét nghiệm lipid.")

    if "Nhịp tim" in cls:
        label, sev, val = cls["Nhịp tim"]
        add_alert("Nhịp tim", sev, f"Nhịp tim {val} l/phút ({label}).",
                  "Theo dõi, nghỉ ngơi; nếu kèm khó thở/chóng mặt nên đi khám.")

    if "SpO2" in cls:
        label, sev, val = cls["SpO2"]
        rec = ("Đến cơ sở y tế ngay - nguy cơ thiếu oxy."
               if sev == "high" else "Theo dõi sát, hít thở sâu, đo lại sau ít phút.")
        add_alert("SpO2", sev, f"SpO2 {val}% ({label}).", rec)

    if "Nhiệt độ" in cls:
        label, sev, val = cls["Nhiệt độ"]
        add_alert("Nhiệt độ", sev, f"Nhiệt độ {val} do C ({label}).",
                  "Hạ sốt, bù nước; sốt cao kéo dài cần đi khám.")

    # ----- Tính điểm rủi ro theo NHÓM BỆNH -----
    def pts(key):
        return _SEVERITY_POINTS[cls[key][1]] if key in cls else 0

    risk_factor = (15 if is_smoker else 0) + (10 if age and age >= 60 else 0)

    cardio = _cap(pts("Huyết áp") + pts("Cholesterol")
                  + max(pts("BMI") - 10, 0) + pts("SpO2") + pts("Nhịp tim") // 2
                  + risk_factor)
    diabetes = _cap(pts("Đường huyết") + max(pts("BMI") - 10, 0)
                    + (10 if is_smoker else 0) + (pts("Huyết áp") // 2))
    hypertension = _cap(pts("Huyết áp") + (pts("BMI") // 2) + risk_factor)

    risk_groups = {
        "Tim mạch": {"score": cardio, "level": _level_from_score(cardio)},
        "Tiểu đường": {"score": diabetes, "level": _level_from_score(diabetes)},
        "Tăng huyết áp": {"score": hypertension,
                          "level": _level_from_score(hypertension)},
    }

    # cảnh báo tổng hợp cho nhóm bệnh ở mức cao
    for name, g in risk_groups.items():
        if g["level"] == "high":
            add_alert(name, "high",
                      f"Nguy cơ {name.lower()} CAO (điểm {g['score']}/100).",
                      "Khuyến nghị đi khám chuyên khoa sớm để được tư vấn.")

    overall_score = max(g["score"] for g in risk_groups.values()) if risk_groups else 0
    overall_level = _level_from_score(overall_score)

    return {
        "classifications": cls,
        "risk_groups": risk_groups,
        "overall_score": overall_score,
        "overall_level": overall_level,
        "alerts": alerts,
    }


# nhãn tiếng Việt cho mức rủi ro
LEVEL_VI = {"normal": "Bình thường", "low": "Thấp",
            "medium": "Trung bình", "high": "Cao"}
LEVEL_COLOR = {"normal": "success", "low": "info",
               "medium": "warning", "high": "danger"}
