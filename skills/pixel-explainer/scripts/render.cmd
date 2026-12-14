@echo off
setlocal
if not defined PIXEL_PYTHON set "PIXEL_PYTHON=python"
"%PIXEL_PYTHON%" -B -X utf8 "%~dp0studio.py" %*
exit /b %errorlevel%
