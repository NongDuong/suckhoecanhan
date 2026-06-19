# TÀI LIỆU PHÂN TÍCH & THIẾT KẾ HỆ THỐNG PHR-AI
### Hệ thống quản lý hồ sơ sức khỏe cá nhân tích hợp AI phân tích & cảnh báo rủi ro

> **Cách xem biểu đồ:** các sơ đồ dưới đây viết bằng **Mermaid**.
> - Trong VSCode: cài extension *"Markdown Preview Mermaid Support"* rồi mở Preview (Ctrl+Shift+V).
> - Hoặc dán từng khối code vào trang **https://mermaid.live** để xuất ảnh PNG/SVG chèn vào Word.

---

## 1. DANH SÁCH CHỨC NĂNG THEO TÁC NHÂN

### 1.1. Chức năng của BỆNH NHÂN (Patient)

| Mã | Chức năng | Mô tả |
|----|-----------|-------|
| BN-01 | Đăng ký tài khoản | Tạo tài khoản bệnh nhân mới |
| BN-02 | Đăng nhập / Đăng xuất | Xác thực vào/ra hệ thống |
| BN-03 | Quản lý hồ sơ cá nhân | Xem & cập nhật thông tin: ngày sinh, giới tính, nhóm máu, chiều cao, bệnh nền, dị ứng, thuốc, tiền sử gia đình, hút thuốc |
| BN-04 | Nhập bản ghi chỉ số | Ghi nhận chỉ số sinh tồn (huyết áp, đường huyết, BMI, nhịp tim, SpO2, cholesterol, nhiệt độ) |
| BN-05 | Xem danh sách bản ghi | Liệt kê lịch sử các lần đo |
| BN-06 | Xem chi tiết bản ghi | Xem 1 bản ghi kèm kết quả phân tích AI |
| BN-07 | Xóa bản ghi | Xóa một lần đo đã nhập |
| BN-08 | Xem dashboard & biểu đồ | Tổng quan chỉ số mới nhất + biểu đồ xu hướng |
| BN-09 | Xem phân tích & cảnh báo rủi ro | Engine luật phân loại chỉ số, chấm điểm 3 nhóm bệnh, sinh cảnh báo (tự động) |
| BN-10 | Chẩn đoán bằng AI (Gemini) | Gọi Gemini 2.5 Flash Lite sinh nhận định ngôn ngữ tự nhiên |

### 1.2. Chức năng của BÁC SĨ (Doctor)

| Mã | Chức năng | Mô tả |
|----|-----------|-------|
| BS-01 | Đăng nhập / Đăng xuất | Xác thực vào/ra hệ thống |
| BS-02 | Xem danh sách bệnh nhân | Danh sách kèm số bản ghi & mức rủi ro mới nhất |
| BS-03 | Thêm bệnh nhân | Tạo tài khoản + hồ sơ sức khỏe cho bệnh nhân |
| BS-04 | Sửa thông tin bệnh nhân | Cập nhật hồ sơ, đổi mật khẩu |
| BS-05 | Xóa bệnh nhân | Xóa bệnh nhân và toàn bộ dữ liệu liên quan |
| BS-06 | Xem chi tiết hồ sơ bệnh nhân | Hồ sơ + phân tích AI + lịch sử bản ghi |
| BS-07 | Xem chi tiết bản ghi | Xem từng lần đo của bệnh nhân |
| BS-08 | Chẩn đoán bằng AI (Gemini) | Gọi Gemini cho bản ghi của bệnh nhân |

---

## 2. TÁC NHÂN VÀ MÔ TẢ (ACTORS)

| Tác nhân | Loại | Mô tả vai trò |
|----------|------|---------------|
| **Bệnh nhân** (Patient) | Người dùng chính | Tự quản lý hồ sơ, nhập chỉ số sức khỏe, xem phân tích rủi ro và chẩn đoán AI của bản thân |
| **Bác sĩ** (Doctor) | Người dùng quản lý | Quản lý (thêm/sửa/xóa) bệnh nhân, theo dõi hồ sơ và phân tích rủi ro của bệnh nhân |
| **Gemini AI** (Hệ thống ngoài) | Tác nhân phụ / hệ thống ngoài | Dịch vụ LLM Google Gemini 2.5 Flash Lite, nhận dữ liệu ca bệnh và trả về nhận định chẩn đoán sơ bộ bằng ngôn ngữ tự nhiên |

> Ghi chú: **AI Engine (luật)** là thành phần BÊN TRONG hệ thống (không phải tác nhân) — tự động chạy khi có bản ghi mới. **Gemini** là tác nhân hệ thống ngoài vì nằm ngoài hệ thống và được gọi qua mạng.

---

## 3. BIỂU ĐỒ USE CASE TỔNG QUÁT

```mermaid
flowchart LR
  BN(["👤 Bệnh nhân"])
  BS(["👨‍⚕️ Bác sĩ"])
  GEM(["🤖 Gemini AI<br/>(hệ thống ngoài)"])

  subgraph HT["HỆ THỐNG PHR-AI"]
    U1(["Đăng ký"])
    U2(["Đăng nhập / Đăng xuất"])
    U3(["Quản lý hồ sơ cá nhân"])
    U4(["Quản lý bản ghi chỉ số"])
    U5(["Xem dashboard & biểu đồ"])
    U6(["Phân tích & cảnh báo rủi ro"])
    U7(["Chẩn đoán bằng AI (Gemini)"])
    U8(["Quản lý bệnh nhân"])
    U9(["Theo dõi hồ sơ bệnh nhân"])
  end

  BN --- U1
  BN --- U2
  BN --- U3
  BN --- U4
  BN --- U5
  BN --- U7

  BS --- U2
  BS --- U8
  BS --- U9
  BS --- U7

  U4 -. include .-> U6
  U5 -. include .-> U6
  U9 -. include .-> U6
  U7 -. uses .-> GEM
```

---

## 4. USE CASE PHÂN RÃ

### 4.1. Phân rã phía BỆNH NHÂN

```mermaid
flowchart LR
  BN(["👤 Bệnh nhân"])

  subgraph QLBG["Quản lý bản ghi chỉ số"]
    A1(["Nhập bản ghi mới"])
    A2(["Xem danh sách bản ghi"])
    A3(["Xem chi tiết bản ghi"])
    A4(["Xóa bản ghi"])
  end
  subgraph QLHS["Quản lý hồ sơ cá nhân"]
    B1(["Xem hồ sơ"])
    B2(["Cập nhật hồ sơ & tiền sử"])
  end
  subgraph PT["Phân tích sức khỏe"]
    C1(["Xem phân tích & cảnh báo (luật)"])
    C2(["Xem biểu đồ xu hướng"])
    C3(["Chẩn đoán bằng AI (Gemini)"])
  end

  BN --- A1 & A2 & A3 & A4
  BN --- B1 & B2
  BN --- C1 & C2 & C3
  A1 -. include .-> C1
```

### 4.2. Phân rã phía BÁC SĨ

```mermaid
flowchart LR
  BS(["👨‍⚕️ Bác sĩ"])

  subgraph QLBN["Quản lý bệnh nhân"]
    D1(["Xem danh sách bệnh nhân"])
    D2(["Thêm bệnh nhân"])
    D3(["Sửa thông tin bệnh nhân"])
    D4(["Xóa bệnh nhân"])
  end
  subgraph TD["Theo dõi & chẩn đoán"]
    E1(["Xem chi tiết hồ sơ bệnh nhân"])
    E2(["Xem chi tiết bản ghi"])
    E3(["Xem phân tích & cảnh báo"])
    E4(["Chẩn đoán bằng AI (Gemini)"])
  end

  BS --- D1 & D2 & D3 & D4
  BS --- E1 & E2 & E3 & E4
  E1 -. include .-> E3
```

---

## 5. ĐẶC TẢ MỘT SỐ USE CASE CHÍNH

### UC-01: Đăng nhập

| Mục | Nội dung |
|-----|----------|
| **Tác nhân** | Bệnh nhân, Bác sĩ |
| **Mô tả** | Người dùng xác thực để vào hệ thống |
| **Tiền điều kiện** | Đã có tài khoản |
| **Luồng chính** | 1. Người dùng mở trang đăng nhập<br>2. Nhập tên đăng nhập & mật khẩu<br>3. Hệ thống kiểm tra (so khớp mật khẩu băm)<br>4. Đúng → tạo session, chuyển tới dashboard (bệnh nhân) hoặc danh sách bệnh nhân (bác sĩ) |
| **Luồng ngoại lệ** | 3a. Sai thông tin → báo lỗi, ở lại trang đăng nhập |
| **Hậu điều kiện** | Phiên đăng nhập được thiết lập (user_id, role) |

### UC-02: Nhập bản ghi chỉ số & phân tích rủi ro

| Mục | Nội dung |
|-----|----------|
| **Tác nhân** | Bệnh nhân |
| **Mô tả** | Nhập chỉ số sinh tồn; hệ thống tự động phân tích và cảnh báo |
| **Tiền điều kiện** | Đã đăng nhập |
| **Luồng chính** | 1. Chọn "Nhập mới"<br>2. Nhập các chỉ số (có thể bỏ trống chỉ số không đo)<br>3. Gửi form<br>4. Hệ thống lưu bản ghi<br>5. **AI Engine** phân loại từng chỉ số theo ngưỡng y khoa<br>6. Tính điểm rủi ro 3 nhóm bệnh + sinh cảnh báo & khuyến nghị<br>7. Lưu kết quả đánh giá; hiển thị trang chi tiết |
| **Luồng ngoại lệ** | 2a. Giá trị không hợp lệ (không phải số) → bỏ qua trường đó |
| **Hậu điều kiện** | Bản ghi + RiskAssessment + Alerts được lưu |

### UC-03: Chẩn đoán bằng AI (Gemini)

| Mục | Nội dung |
|-----|----------|
| **Tác nhân** | Bệnh nhân / Bác sĩ; **Gemini AI** (hệ thống ngoài) |
| **Mô tả** | Sinh nhận định chẩn đoán bằng ngôn ngữ tự nhiên dựa trên chỉ số + kết quả engine luật |
| **Tiền điều kiện** | Đã đăng nhập; đang xem chi tiết một bản ghi |
| **Luồng chính** | 1. Bấm "Chẩn đoán bằng AI"<br>2. Hệ thống dựng prompt từ hồ sơ + chỉ số + kết quả engine luật<br>3. Gọi Gemini API (generateContent)<br>4. Nhận văn bản nhận định<br>5. Hiển thị kết quả kèm nhãn "Gemini" |
| **Luồng ngoại lệ** | 3a. Chưa cấu hình API key → báo "chưa cấu hình"<br>3b. Lỗi mạng / API → thông báo lỗi, **fallback** giữ nguyên kết quả engine luật |
| **Hậu điều kiện** | Hiển thị nhận định AI (không bắt buộc lưu DB) |

### UC-04: Quản lý bệnh nhân (Thêm/Sửa/Xóa)

| Mục | Nội dung |
|-----|----------|
| **Tác nhân** | Bác sĩ |
| **Mô tả** | CRUD tài khoản & hồ sơ bệnh nhân |
| **Tiền điều kiện** | Đã đăng nhập với vai trò bác sĩ |
| **Luồng chính (Thêm)** | 1. Chọn "Thêm bệnh nhân"<br>2. Nhập tài khoản + thông tin hồ sơ<br>3. Hệ thống kiểm tra trùng tên đăng nhập<br>4. Tạo User (role=patient) + HealthProfile |
| **Luồng chính (Sửa)** | Chọn bệnh nhân → sửa hồ sơ/đổi mật khẩu → lưu |
| **Luồng chính (Xóa)** | Chọn xóa → xác nhận → xóa User + dữ liệu liên quan (cascade) |
| **Luồng ngoại lệ** | 3a. Trùng tên đăng nhập → báo lỗi |
| **Hậu điều kiện** | Dữ liệu bệnh nhân được thêm/cập nhật/xóa |

---

## 6. BIỂU ĐỒ TRÌNH TỰ (SEQUENCE)

### 6.1. Đăng nhập

```mermaid
sequenceDiagram
  actor U as Người dùng
  participant V as Trình duyệt (UI)
  participant C as auth.py (Controller)
  participant DB as CSDL (users)

  U->>V: Nhập username, password
  V->>C: POST /login
  C->>DB: query User theo username
  DB-->>C: User (hoặc None)
  C->>C: check_password (hash)
  alt Đúng thông tin
    C->>C: Tạo session (user_id, role)
    C-->>V: Redirect /dashboard hoặc /patients
    V-->>U: Hiển thị trang chính
  else Sai thông tin
    C-->>V: Thông báo lỗi
    V-->>U: Ở lại trang đăng nhập
  end
```

### 6.2. Nhập chỉ số & phân tích rủi ro (engine luật)

```mermaid
sequenceDiagram
  actor BN as Bệnh nhân
  participant V as Trình duyệt (UI)
  participant C as routes.py (Controller)
  participant AI as ai_engine.py
  participant DB as CSDL

  BN->>V: Điền form chỉ số
  V->>C: POST /records/new
  C->>DB: Lưu HealthRecord
  DB-->>C: record.id
  C->>AI: analyze(record, profile)
  AI->>AI: Phân loại chỉ số theo ngưỡng
  AI->>AI: Tính điểm 3 nhóm bệnh + sinh cảnh báo
  AI-->>C: {risk_groups, alerts, overall}
  C->>DB: Lưu RiskAssessment + Alerts
  C-->>V: Redirect trang chi tiết
  V-->>BN: Hiển thị phân tích & cảnh báo
```

### 6.3. Chẩn đoán bằng AI (Gemini)

```mermaid
sequenceDiagram
  actor U as Người dùng
  participant V as Trình duyệt (UI)
  participant C as routes.py (Controller)
  participant AI as ai_engine.py
  participant G as gemini.py
  participant API as Gemini API (ngoài)

  U->>V: Bấm "Chẩn đoán bằng AI"
  V->>C: POST /records/{id}/diagnose
  C->>AI: analyze(record, profile)
  AI-->>C: rule_result
  C->>G: diagnose(record, profile, rule_result)
  G->>G: Dựng prompt tiếng Việt
  alt Có API key & mạng OK
    G->>API: POST generateContent(prompt)
    API-->>G: Văn bản nhận định
    G-->>C: {ok:true, text}
  else Chưa có key / lỗi mạng
    G-->>C: {ok:false, text fallback}
  end
  C-->>V: Render kết quả
  V-->>U: Hiển thị nhận định AI
```

### 6.4. Thêm bệnh nhân (Bác sĩ)

```mermaid
sequenceDiagram
  actor BS as Bác sĩ
  participant V as Trình duyệt (UI)
  participant C as routes.py (Controller)
  participant DB as CSDL

  BS->>V: Mở form "Thêm bệnh nhân"
  V->>C: POST /patients/new
  C->>DB: Kiểm tra trùng username
  alt Username chưa tồn tại
    C->>DB: Tạo User(role=patient) + HealthProfile
    DB-->>C: OK
    C-->>V: Redirect chi tiết bệnh nhân
    V-->>BS: Hiển thị hồ sơ vừa tạo
  else Username đã tồn tại
    C-->>V: Báo lỗi trùng tên
    V-->>BS: Ở lại form
  end
```

---

## 7. BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY)

### 7.1. Nhập chỉ số & phân tích tự động

```mermaid
flowchart TD
  S([Bắt đầu]) --> A[Mở form nhập chỉ số]
  A --> B[Nhập các chỉ số sức khỏe]
  B --> C[Gửi form]
  C --> D[Lưu bản ghi vào CSDL]
  D --> E[AI Engine: phân loại từng chỉ số theo ngưỡng]
  E --> F[Tính điểm rủi ro 3 nhóm bệnh]
  F --> G{Có chỉ số bất thường?}
  G -- Có --> H[Sinh cảnh báo + khuyến nghị]
  G -- Không --> I[Đánh giá: bình thường]
  H --> J[Lưu RiskAssessment + Alerts]
  I --> J
  J --> K[Hiển thị trang phân tích]
  K --> T([Kết thúc])
```

### 7.2. Chẩn đoán bằng Gemini (có fallback)

```mermaid
flowchart TD
  S([Bắt đầu]) --> A[Bấm 'Chẩn đoán bằng AI']
  A --> B[Chạy engine luật lấy kết quả nền]
  B --> C{Đã cấu hình<br/>API key?}
  C -- Không --> F[Trả thông báo: chưa cấu hình key]
  C -- Có --> D[Dựng prompt & gọi Gemini API]
  D --> E{Gọi thành công?}
  E -- Có --> G[Hiển thị nhận định từ Gemini]
  E -- Không --> H[Thông báo lỗi + giữ kết quả engine luật]
  F --> K[Hiển thị kết quả]
  G --> K
  H --> K
  K --> T([Kết thúc])
```

---

## 8. BIỂU ĐỒ TRẠNG THÁI (STATE)

### 8.1. Trạng thái của một Bản ghi chỉ số (HealthRecord)

```mermaid
stateDiagram-v2
  [*] --> Nhap_lieu: Mở form
  Nhap_lieu --> Da_luu: Lưu thành công
  Da_luu --> Da_phan_tich: AI Engine đánh giá
  Da_phan_tich --> Da_chan_doan_AI: Gọi Gemini (tùy chọn)
  Da_chan_doan_AI --> Da_phan_tich: Chẩn đoán lại
  Da_phan_tich --> [*]: Xóa bản ghi
  Da_chan_doan_AI --> [*]: Xóa bản ghi
```

### 8.2. Trạng thái phiên người dùng (Session)

```mermaid
stateDiagram-v2
  [*] --> Khach: Chưa đăng nhập
  Khach --> Dang_nhap_BN: Đăng nhập (patient)
  Khach --> Dang_nhap_BS: Đăng nhập (doctor)
  Dang_nhap_BN --> Khach: Đăng xuất
  Dang_nhap_BS --> Khach: Đăng xuất
  Dang_nhap_BN --> [*]
  Dang_nhap_BS --> [*]
```

---

## 9. BIỂU ĐỒ LỚP (CLASS DIAGRAM)

```mermaid
classDiagram
  class User {
    +int id
    +string username
    +string password_hash
    +string role
    +string full_name
    +string email
    +datetime created_at
    +set_password(raw)
    +check_password(raw) bool
  }
  class HealthProfile {
    +int id
    +int user_id
    +date date_of_birth
    +string gender
    +string blood_type
    +float height_cm
    +string chronic_diseases
    +string allergies
    +string medications
    +bool is_smoker
    +string family_history
    +age() int
  }
  class HealthRecord {
    +int id
    +int user_id
    +datetime recorded_at
    +float weight_kg
    +float height_cm
    +int systolic
    +int diastolic
    +int heart_rate
    +float glucose
    +float cholesterol
    +float temperature
    +int spo2
    +string note
    +bmi() float
  }
  class RiskAssessment {
    +int id
    +int user_id
    +int record_id
    +datetime created_at
    +string overall_level
    +int overall_score
    +string details_json
  }
  class Alert {
    +int id
    +int assessment_id
    +string category
    +string severity
    +string message
    +string recommendation
  }
  class AIEngine {
    <<service>>
    +analyze(record, profile) dict
    +classify_bmi()
    +classify_blood_pressure()
    +classify_glucose()
  }
  class GeminiService {
    <<service>>
    +is_configured() bool
    +diagnose(record, profile, rule_result) dict
  }

  User "1" --> "1" HealthProfile : có
  User "1" --> "0..*" HealthRecord : ghi nhận
  User "1" --> "0..*" RiskAssessment : sở hữu
  HealthRecord "1" --> "1" RiskAssessment : được đánh giá
  RiskAssessment "1" --> "0..*" Alert : sinh ra
  AIEngine ..> HealthRecord : phân tích
  AIEngine ..> RiskAssessment : tạo
  GeminiService ..> RiskAssessment : dùng kết quả
```

---

## 10. THIẾT KẾ CƠ SỞ DỮ LIỆU

### 10.1. Sơ đồ thực thể - quan hệ (ERD)

```mermaid
erDiagram
  USERS ||--|| HEALTH_PROFILES : "1-1"
  USERS ||--o{ HEALTH_RECORDS : "1-n"
  USERS ||--o{ RISK_ASSESSMENTS : "1-n"
  HEALTH_RECORDS ||--|| RISK_ASSESSMENTS : "1-1"
  RISK_ASSESSMENTS ||--o{ ALERTS : "1-n"

  USERS {
    int id PK
    string username UK
    string password_hash
    string role
    string full_name
    string email
    datetime created_at
  }
  HEALTH_PROFILES {
    int id PK
    int user_id FK
    date date_of_birth
    string gender
    string blood_type
    float height_cm
    string chronic_diseases
    string allergies
    string medications
    bool is_smoker
    string family_history
  }
  HEALTH_RECORDS {
    int id PK
    int user_id FK
    datetime recorded_at
    float weight_kg
    float height_cm
    int systolic
    int diastolic
    int heart_rate
    float glucose
    float cholesterol
    float temperature
    int spo2
    string note
  }
  RISK_ASSESSMENTS {
    int id PK
    int user_id FK
    int record_id FK
    datetime created_at
    string overall_level
    int overall_score
    string details_json
  }
  ALERTS {
    int id PK
    int assessment_id FK
    string category
    string severity
    string message
    string recommendation
  }
```

### 10.2. Mô tả chi tiết các bảng

**Bảng `users`** — tài khoản người dùng
| Trường | Kiểu | Ràng buộc | Mô tả |
|--------|------|-----------|-------|
| id | INTEGER | PK, AI | Khóa chính |
| username | TEXT | UNIQUE, NOT NULL | Tên đăng nhập |
| password_hash | TEXT | NOT NULL | Mật khẩu đã băm |
| role | TEXT | | `patient` / `doctor` |
| full_name | TEXT | | Họ tên |
| email | TEXT | | Email |
| created_at | DATETIME | | Ngày tạo |

**Bảng `health_profiles`** — hồ sơ sức khỏe (1-1 với users)
| Trường | Kiểu | Ràng buộc | Mô tả |
|--------|------|-----------|-------|
| id | INTEGER | PK | Khóa chính |
| user_id | INTEGER | FK→users, UNIQUE | Chủ hồ sơ |
| date_of_birth | DATE | | Ngày sinh |
| gender | TEXT | | Giới tính |
| blood_type | TEXT | | Nhóm máu |
| height_cm | REAL | | Chiều cao |
| chronic_diseases | TEXT | | Bệnh nền |
| allergies | TEXT | | Dị ứng |
| medications | TEXT | | Thuốc đang dùng |
| is_smoker | BOOLEAN | | Có hút thuốc |
| family_history | TEXT | | Tiền sử gia đình |

**Bảng `health_records`** — bản ghi chỉ số (1-n với users)
| Trường | Kiểu | Ràng buộc | Mô tả |
|--------|------|-----------|-------|
| id | INTEGER | PK | Khóa chính |
| user_id | INTEGER | FK→users | Người đo |
| recorded_at | DATETIME | | Thời điểm đo |
| weight_kg | REAL | | Cân nặng |
| height_cm | REAL | | Chiều cao |
| systolic | INTEGER | | Huyết áp tâm thu |
| diastolic | INTEGER | | Huyết áp tâm trương |
| heart_rate | INTEGER | | Nhịp tim |
| glucose | REAL | | Đường huyết |
| cholesterol | REAL | | Cholesterol |
| temperature | REAL | | Nhiệt độ |
| spo2 | INTEGER | | Nồng độ oxy máu |
| note | TEXT | | Ghi chú |

**Bảng `risk_assessments`** — kết quả đánh giá rủi ro (1-1 với health_records)
| Trường | Kiểu | Ràng buộc | Mô tả |
|--------|------|-----------|-------|
| id | INTEGER | PK | Khóa chính |
| user_id | INTEGER | FK→users | Chủ hồ sơ |
| record_id | INTEGER | FK→health_records | Bản ghi được đánh giá |
| created_at | DATETIME | | Thời điểm đánh giá |
| overall_level | TEXT | | normal/low/medium/high |
| overall_score | INTEGER | | Điểm tổng (0–100) |
| details_json | TEXT | | JSON điểm từng nhóm bệnh |

**Bảng `alerts`** — cảnh báo (1-n với risk_assessments)
| Trường | Kiểu | Ràng buộc | Mô tả |
|--------|------|-----------|-------|
| id | INTEGER | PK | Khóa chính |
| assessment_id | INTEGER | FK→risk_assessments | Lần đánh giá |
| category | TEXT | | Nhóm chỉ số (Huyết áp, Đường huyết...) |
| severity | TEXT | | low / medium / high |
| message | TEXT | | Nội dung cảnh báo |
| recommendation | TEXT | | Khuyến nghị hành động |

---

## 11. SƠ ĐỒ KIẾN TRÚC TRIỂN KHAI (BỔ SUNG)

```mermaid
flowchart LR
  subgraph Client["Máy người dùng"]
    BR["Trình duyệt<br/>Bootstrap + Chart.js"]
  end
  subgraph Server["Máy chủ ứng dụng (Flask)"]
    RT["Controller<br/>routes.py / auth.py"]
    AI["AI Engine<br/>ai_engine.py"]
    GS["Gemini Service<br/>gemini.py"]
    MD["Models (ORM)<br/>models.py"]
    DB[("SQLite<br/>health.db")]
  end
  EXT["Google Gemini API<br/>(2.5 Flash Lite)"]

  BR <-->|HTTP| RT
  RT --> AI
  RT --> GS
  RT --> MD
  MD --> DB
  GS -->|HTTPS| EXT
```

---

*Tài liệu sinh kèm hệ thống PHR-AI — khớp với mã nguồn thực tế trong thư mục `app/`.*
