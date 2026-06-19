@echo off
REM ============================================================
REM  Cai dat tu dong he thong PHR-AI (Windows)
REM  Tao venv, cai thu vien, tao du lieu mau
REM ============================================================
echo [1/4] Tao moi truong ao venv...
python -m venv venv

echo [2/4] Kich hoat venv va nang cap pip...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip

echo [3/4] Cai dat thu vien...
pip install -r requirements.txt

echo [4/4] Tao du lieu mau...
python seed_data.py

echo.
echo ============================================================
echo  HOAN TAT! De chay ung dung:
echo     venv\Scripts\activate
echo     python run.py
echo  Mo trinh duyet: http://127.0.0.1:5000
echo  Tai khoan: benhnhan/123456  hoac  bacsi/123456
echo ============================================================
pause
