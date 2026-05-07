@echo off
echo Starting IRCTC PNR AI Agent Dashboard...
echo Open: http://localhost:8501
"C:\Users\SASWANTH\AppData\Local\Programs\Python\Python39\Scripts\streamlit.exe" run app.py --server.port 8501 --server.headless false
pause
