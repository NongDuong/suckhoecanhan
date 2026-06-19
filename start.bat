@echo off
REM ============================================================
REM  CHAY UNG DUNG PHR-AI  (bam dup file nay la chay)
REM  Dung python trong venv -> chac chan co Flask
REM ============================================================
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
  echo [!] Chua co venv. Dang tao va cai dat...
  python -m venv venv
  venv\Scripts\python.exe -m pip install -r requirements.txt
  venv\Scripts\python.exe seed_data.py
)

echo.
echo ============================================================
echo  Server dang chay tai:  http://127.0.0.1:5000
echo  Tai khoan:  benhnhan/123456   hoac   bacsi/123456
echo  (Nhan CTRL+C de dung server)
echo ============================================================
echo.
start "" http://127.0.0.1:5000
venv\Scripts\python.exe run.py
pause
