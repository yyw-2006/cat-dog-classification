@echo off
REM Cat Dog Recognition System Startup Script (Windows)
setlocal enabledelayedexpansion

REM Default configuration
set PYTHON_CMD=python
set VENV_NAME=cat_dog_env
set HOST=127.0.0.1
set PORT=5000
set WORKERS=4
set ENVIRONMENT=development

REM Show help information
if "%1"=="--help" goto :show_help
if "%1"=="-h" goto :show_help
if "%1"=="" goto :show_help

goto :parse_args

:show_help
echo Cat Dog Recognition System Startup Script (Windows)
echo.
echo Usage: %0 [command] [options]
echo.
echo Commands:
echo   dev         Start development server
echo   prod        Start production server
echo   init        Initialize environment and database
echo   test        Run tests
echo   clean       Clean temporary files
echo.
echo Options:
echo   -p PORT     Specify port (default: 5000)
echo   -H HOST     Specify host (default: 127.0.0.1)
echo.
echo Examples:
echo   %0 dev                    Start in development mode
echo   %0 prod -p 8000          Start production on port 8000
echo   %0 init                   Initialize environment
goto :eof

:parse_args
set COMMAND=%1
shift

:parse_loop
if "%1"=="" goto :execute_command
if "%1"=="-p" (
    set PORT=%2
    shift
    shift
    goto :parse_loop
)
if "%1"=="-H" (
    set HOST=%2
    shift
    shift
    goto :parse_loop
)
shift
goto :parse_loop

:execute_command
if "%COMMAND%"=="dev" goto :start_dev
if "%COMMAND%"=="prod" goto :start_prod
if "%COMMAND%"=="init" goto :init_system
if "%COMMAND%"=="test" goto :run_tests
if "%COMMAND%"=="clean" goto :clean_temp
echo Unknown command: %COMMAND%
echo Use '%0 --help' for help
goto :eof

:check_python
echo Checking Python environment...
%PYTHON_CMD% --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found
    echo Please install Python 3.8 or higher
    exit /b 1
)
echo Python version: 
%PYTHON_CMD% --version
goto :eof

:create_venv
if not exist "%VENV_NAME%" (
    echo Creating virtual environment: %VENV_NAME%
    %PYTHON_CMD% -m venv %VENV_NAME%
)

echo Activating virtual environment
call %VENV_NAME%\Scripts\activate.bat
goto :eof

:install_dependencies
echo Installing Python dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Dependencies installation completed
goto :eof

:create_directories
echo Creating necessary directories...
if not exist "uploads\images" mkdir uploads\images
if not exist "processed\images" mkdir processed\images
if not exist "models" mkdir models
if not exist "logs" mkdir logs
echo Directory creation completed
goto :eof

:setup_environment
set FLASK_ENV=%ENVIRONMENT%
set PYTHONPATH=%CD%

if exist ".env" (
    echo Found environment file: .env
) else if exist "config\.env.example" (
    echo .env file not found, copying example file
    copy config\.env.example .env
    echo Please edit .env file to set correct configuration
)
goto :eof

:init_database
echo Initializing database...
python init_db.py
echo Database initialization completed
goto :eof

:start_dev
call :check_python
call :create_venv
call :setup_environment

echo Starting development server...
echo Access URL: http://%HOST%:%PORT%
echo Press Ctrl+C to stop server
echo.

python run.py --host %HOST% --port %PORT% --debug
goto :eof

:start_prod
call :check_python
call :create_venv
call :setup_environment

echo Starting production server...
echo Workers: %WORKERS%
echo Access URL: http://%HOST%:%PORT%
echo.

REM Check if waitress is installed
pip show waitress >nul 2>&1
if errorlevel 1 (
    echo Installing waitress...
    pip install waitress
)

python -c "from waitress import serve; from run import app; serve(app, host='%HOST%', port=%PORT%, threads=%WORKERS%)"
goto :eof

:init_system
echo Starting system initialization...

call :check_python
call :create_venv
call :install_dependencies
call :create_directories
call :setup_environment
call :init_database

echo.
echo System initialization completed!
echo Run '%0 dev' to start development server
echo Run '%0 prod' to start production server
goto :eof

:run_tests
call :check_python
call :create_venv
call :setup_environment

echo Running test suite...
set FLASK_ENV=testing

python -m pytest tests/ -v
goto :eof

:clean_temp
echo Cleaning temporary files...

REM Clean Python cache
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /s /q *.pyc >nul 2>&1

echo Cleanup completed
goto :eof