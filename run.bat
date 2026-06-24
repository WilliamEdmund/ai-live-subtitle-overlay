@echo off
cd /d "%~dp0"
call conda activate twitch_sub
python -m src.main
pause
