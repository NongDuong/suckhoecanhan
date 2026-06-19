# PHR-AI — Hệ thống quản lý hồ sơ sức khỏe cá nhân tích hợp AI

Đồ án demo: quản lý hồ sơ sức khỏe cá nhân, tích hợp **AI phân tích & cảnh báo
rủi ro sức khỏe** (tăng huyết áp, tiểu đường, tim mạch) dựa trên ngưỡng y khoa
chuẩn (WHO / AHA / ADA) — giải thích được, chạy offline.

> Xem thiết kế chi tiết (chức năng, kiến trúc, CSDL, ngưỡng y khoa) trong `docs.txt`.

## Công nghệ
Python 3.10 · Flask · SQLAlchemy · SQLite · Bootstrap 5 · Chart.js (đóng gói trong `venv`).

## Cài đặt & chạy (Windows)

**Cách 1 — tự động:**
```
setup.bat
venv\Scripts\activate
python run.py
```

**Cách 2 — thủ công:**
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py      REM tạo dữ liệu mẫu
python run.py
```

Mở trình duyệt: <http://127.0.0.1:5000>

### Linux / macOS
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed_data.py
python run.py
```

## Cấu hình Gemini (chẩn đoán bằng AI)
Chức năng "Chẩn đoán bằng AI" gọi **Google Gemini 2.5 Flash Lite**. Cần API key
(miễn phí) tại <https://aistudio.google.com/app/apikey>.

Đặt API key trước khi chạy (PowerShell):
```powershell
$env:GEMINI_API_KEY = "DAN_API_KEY_CUA_BAN"
python run.py
```
Hoặc dán thẳng key vào `app/config.py` (dòng `GEMINI_API_KEY = ...`) — chỉ nên dùng cho demo.

> Nếu **không** đặt key, app vẫn chạy bình thường: nút chẩn đoán sẽ báo chưa cấu hình,
> còn phần phân tích & cảnh báo bằng engine luật vẫn hoạt động đầy đủ (offline).

## Tài khoản demo
| Vai trò    | Tài khoản  | Mật khẩu |
|------------|------------|----------|
| Bệnh nhân  | `benhnhan` | `123456` |
| Bác sĩ     | `bacsi`    | `123456` |

Tài khoản bệnh nhân đã có sẵn 6 bản ghi chỉ số (xu hướng xấu dần) để minh họa
biểu đồ và cảnh báo rủi ro của AI Engine.

## Chức năng chính
1. Xác thực & phân quyền (bệnh nhân / bác sĩ).
2. Quản lý hồ sơ sức khỏe cá nhân (tiền sử, yếu tố nguy cơ).
3. Nhập / xem / xóa bản ghi chỉ số sinh tồn (CRUD).
4. **AI phân tích & cảnh báo rủi ro** — chấm điểm 3 nhóm bệnh, sinh cảnh báo + khuyến nghị.
5. Dashboard + biểu đồ xu hướng.
6. Bác sĩ theo dõi danh sách & hồ sơ bệnh nhân.

## Cấu trúc
```
app/
  __init__.py    # khởi tạo Flask + DB
  config.py      # cấu hình
  models.py      # 5 bảng DB (ORM)
  ai_engine.py   # LÕI AI: phân loại chỉ số + chấm điểm rủi ro + cảnh báo
  auth.py        # đăng ký / đăng nhập
  routes.py      # nghiệp vụ chính
  templates/     # giao diện
  static/        # CSS
run.py           # khởi chạy
seed_data.py     # dữ liệu mẫu
```
