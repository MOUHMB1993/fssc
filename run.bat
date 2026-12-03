@echo off
cd /d D:\FSSC_Assistant
.venv\Scripts\python.exe -m streamlit run app\main.py --server.address localhost --server.headless true --browser.gatherUsageStats false
pause
