@echo off
REM Setup project virtualenv (Windows) and install backend requirements
IF NOT EXIST venv (
    python -m venv venv
)
call venv\Scripts\activate
pip install --upgrade pip
pip install -r backend\requirements.txt
echo\
Setup complete. To start the Django dev server:
echo Activate the venv: call venv\Scripts\activate
echo Run migrations: python manage.py migrate
echo Start dev server: python manage.py runserver
echo Or (if Channels installed) run Daphne: daphne -b 0.0.0.0 -p 8000 core.asgi:application
pause