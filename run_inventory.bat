@echo off
cd /d D:\FSSC_Assistant
.venv\Scripts\python.exe -m fssc.inventory --source "D:\8-FSSC 22000 UOM 2026" --out "D:\FSSC_Assistant\reports"
pause
