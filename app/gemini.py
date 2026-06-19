"""
Tích hợp Google Gemini 2.5 Flash Lite để sinh CHẨN ĐOÁN sơ bộ
bằng ngôn ngữ tự nhiên.

- Đọc API key từ config (biến môi trường GEMINI_API_KEY).
- Xây prompt từ chỉ số bệnh nhân + kết quả phân tích của rule-engine.
- Gọi REST API generateContent.
- Nếu không có key / lỗi mạng -> trả về thông báo fallback (không làm sập app).
"""
import requests
from flask import current_app

API_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "{model}:generateContent")


def is_configured():
    return bool(current_app.config.get("GEMINI_API_KEY"))


def _build_prompt(record, profile, rule_result):
    """Tạo prompt tiếng Việt mô tả ca bệnh cho Gemini."""
    lines = ["Bạn là trợ lý y khoa AI. Dựa trên dữ liệu sức khỏe dưới đây,",
             "hãy đưa ra NHẬN ĐỊNH SƠ BỘ ngắn gọn bằng tiếng Việt gồm:",
             "1) Đánh giá tổng quát tình trạng; 2) Các nguy cơ chính cần lưu ý;",
             "3) Khuyến nghị lối sống & dinh dưỡng; 4) Có cần đi khám bác sĩ không.",
             "Trả lời rõ ràng, có gạch đầu dòng, không quá 250 từ.",
             "Luôn nhắc đây chỉ là tham khảo, không thay thế chẩn đoán y khoa.",
             "", "=== THÔNG TIN BỆNH NHÂN ==="]

    if profile:
        if profile.age:
            lines.append(f"- Tuổi: {profile.age}")
        if profile.gender:
            lines.append(f"- Giới tính: {profile.gender}")
        lines.append(f"- Hút thuốc: {'Có' if profile.is_smoker else 'Không'}")
        if profile.chronic_diseases:
            lines.append(f"- Bệnh nền: {profile.chronic_diseases}")
        if profile.family_history:
            lines.append(f"- Tiền sử gia đình: {profile.family_history}")

    lines.append("=== CHỈ SỐ ĐO ===")
    metrics = [
        ("BMI", record.bmi, ""),
        ("Huyết áp", f"{record.systolic}/{record.diastolic}" if record.systolic else None, "mmHg"),
        ("Đường huyết", record.glucose, "mg/dL"),
        ("Cholesterol", record.cholesterol, "mg/dL"),
        ("Nhịp tim", record.heart_rate, "l/phút"),
        ("SpO2", record.spo2, "%"),
        ("Nhiệt độ", record.temperature, "°C"),
    ]
    for name, val, unit in metrics:
        if val is not None:
            lines.append(f"- {name}: {val} {unit}".strip())

    lines.append("=== KẾT QUẢ PHÂN TÍCH SƠ BỘ (hệ thống luật) ===")
    lines.append(f"- Mức rủi ro tổng thể: {rule_result['overall_level']} "
                 f"({rule_result['overall_score']}/100)")
    for name, g in rule_result["risk_groups"].items():
        lines.append(f"- Nguy cơ {name}: {g['level']} ({g['score']}/100)")
    if rule_result["alerts"]:
        lines.append("- Cảnh báo: " +
                     "; ".join(a["message"] for a in rule_result["alerts"]))

    return "\n".join(lines)


def diagnose(record, profile, rule_result):
    """
    Gọi Gemini sinh chẩn đoán. Trả về dict:
      {ok: bool, text: str, source: 'gemini'|'fallback'}
    """
    if not is_configured():
        return {"ok": False, "source": "fallback",
                "text": ("Chưa cấu hình GEMINI_API_KEY nên chưa thể gọi Gemini. "
                         "Hệ thống vẫn phân tích bằng engine luật ở trên. "
                         "Đặt biến môi trường GEMINI_API_KEY rồi thử lại.")}

    model = current_app.config["GEMINI_MODEL"]
    key = current_app.config["GEMINI_API_KEY"]
    prompt = _build_prompt(record, profile, rule_result)

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 600},
    }
    try:
        resp = requests.post(
            API_URL.format(model=model),
            params={"key": key},
            json=payload,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        return {"ok": True, "source": "gemini", "text": text}
    except Exception as e:  # noqa: BLE001 - demo: bắt mọi lỗi để không sập app
        return {"ok": False, "source": "fallback",
                "text": f"Không gọi được Gemini ({type(e).__name__}: {e}). "
                        f"Vui lòng kiểm tra API key/kết nối mạng. "
                        f"Phân tích bằng engine luật ở trên vẫn có hiệu lực."}
