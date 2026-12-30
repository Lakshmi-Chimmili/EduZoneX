@echo off
title "Guntur District School-Need & Spatial Screening Web GIS (AUTH-S14-UI-DEV-01)"
echo Starting Guntur Read-Only Web GIS Server on http://127.0.0.1:8765/ ...
echo Press Ctrl+C to stop the server.
start "" http://127.0.0.1:8765/
"C:\Program Files\QGIS 3.44.16\bin\python-qgis-ltr.bat" "%~dp0server.py" --host 127.0.0.1 --port 8765
