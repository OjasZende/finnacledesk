@echo off
cd /d c:\Users\OJAS\Workspaces\FinnacleDesk
call .venv\Scripts\activate.bat
python -m pytest tests\test_module2.py -v --tb=short
