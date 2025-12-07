@echo off
echo Setting up Django Ninja + Vue 3 project...

echo.
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Creating environment file...
if not exist .env (
    copy .env.example .env
    echo Created .env file from template
) else (
    echo .env file already exists
)

echo.
echo Running database migrations...
python manage.py makemigrations api
python manage.py migrate

echo.
echo Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo.
echo Setup complete!
echo.
echo To start the development servers:
echo 1. Backend: python manage.py runserver
echo 2. Frontend: cd frontend && npm run dev
echo.
echo API will be available at: http://localhost:8000/api/
echo Frontend will be available at: http://localhost:5173/
echo API docs will be available at: http://localhost:8000/api/docs

pause