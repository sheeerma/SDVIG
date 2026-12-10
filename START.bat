@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto ready
where py >nul 2>nul
if errorlevel 1 goto usepython
py -3 -m venv .venv || goto error
goto ready
:usepython
python -m venv .venv || goto error
:ready
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto error
"%PY%" manage.py migrate --noinput || goto error
"%PY%" manage.py seed_articles || goto error
echo http://127.0.0.1:8000/articles
start "" /b "%PY%" -c "import time,webbrowser;time.sleep(3);webbrowser.open('http://127.0.0.1:8000/articles')"
"%PY%" manage.py runserver 127.0.0.1:8000 --noreload
if errorlevel 1 goto error
exit /b
:error
echo Check the error above. Python 3.12 or 3.14 with pip is required.
pause
