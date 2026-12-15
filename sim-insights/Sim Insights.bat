@echo off
rem Opens Sim Insights in your browser and keeps it live. No window stays open;
rem the background server stops by itself about a minute after you close the page.
where pythonw >nul 2>nul && (start "" pythonw "%~dp0serve.py") || (start "" /min python "%~dp0serve.py")
