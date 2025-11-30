@echo off
chcp 65001 > nul
echo Запуск JIRA Analytics...
python run_analytics.py
pause