"""Cấu hình ứng dụng PHR-AI."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


def _load_gemini_key():
    """Đọc API key Gemini theo thứ tự ưu tiên:
    1) Biến môi trường GEMINI_API_KEY
    2) File gemini_key.txt ở thư mục gốc (KHÔNG đưa lên git - xem .gitignore)
    3) Rỗng (app vẫn chạy, chỉ tắt chức năng chẩn đoán Gemini).
    """
    env = os.environ.get("GEMINI_API_KEY", "").strip()
    if env:
        return env
    key_file = os.path.join(BASE_DIR, "gemini_key.txt")
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "phr-ai-demo-secret-key-2026")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "health.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Cấu hình Gemini API ---
    # Lấy API key miễn phí tại: https://aistudio.google.com/app/apikey
    # Đặt key bằng 1 trong 2 cách: biến môi trường GEMINI_API_KEY,
    # hoặc tạo file gemini_key.txt (đã được .gitignore bỏ qua).
    GEMINI_API_KEY = _load_gemini_key()
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite")
