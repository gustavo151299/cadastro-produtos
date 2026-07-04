@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo  Sistema de Cadastro de Produtos - UNIASSELVI
echo ============================================
echo.
echo Instalando dependencias (Flask), aguarde...
pip install flask >nul 2>^&1
echo.
echo Iniciando o servidor em http://127.0.0.1:5000
echo Para encerrar, feche esta janela.
start "" http://127.0.0.1:5000
python app.py
pause
