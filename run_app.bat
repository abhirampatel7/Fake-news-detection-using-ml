@echo off
set TF_ENABLE_ONEDNN_OPTS=0
start /b python -m streamlit run streamlit_app.py
timeout /t 5 /nobreak > nul
start http://localhost:8502
