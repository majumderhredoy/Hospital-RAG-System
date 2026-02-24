@echo off
echo.
echo ==========================================
echo    CITY GENERAL HOSPITAL - AI ASSISTANT
echo ==========================================
echo.
echo Starting Hospital RAG System...
echo.

call venv\Scripts\activate
python startup.py

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Startup checks failed!
    echo Please check the errors above.
    pause
    exit /b 1
)

echo.
echo Launching web interface...
echo Opening http://localhost:8501
echo.
streamlit run app.py

pause