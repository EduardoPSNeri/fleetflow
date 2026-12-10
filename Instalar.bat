@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1

if not exist "FleetFlow.exe" (
    echo FleetFlow.exe ausente. Extraia o pacote Windows publicado no GitHub Actions.
    goto :erro
)

if not exist "frontend\dist\index.html" (
    echo Interface compilada ausente. Extraia o pacote Windows publicado no GitHub Actions.
    goto :erro
)

call :buscar_python
if not errorlevel 1 goto :criar_ambiente
where winget.exe >nul 2>&1
if errorlevel 1 (
    echo Instale o Python 3.12 x64 com o Python Launcher via python.org e execute este arquivo novamente.
    goto :erro
)
echo Instalando Python 3.12 para o usuario atual...
winget install --exact --id Python.Python.3.12 --source winget --scope user --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto :erro
call :buscar_python
if errorlevel 1 (
    echo Python instalado. Feche esta janela e execute Instalar.bat novamente para atualizar o PATH.
    goto :erro
)

:criar_ambiente
if exist ".venv\Scripts\python.exe" goto :dependencias
%FLEETFLOW_PYTHON% -m venv ".venv"
if errorlevel 1 goto :erro

:dependencias
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if not errorlevel 1 goto :instalar_pacotes
echo Recuperando o pip do ambiente virtual...
".venv\Scripts\python.exe" -I -m ensurepip --upgrade
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if errorlevel 1 (
    echo Nao foi possivel recuperar o pip. Repare a instalacao do Python 3.12 com o componente pip.
    goto :erro
)

:instalar_pacotes
echo Instalando dependencias do FleetFlow...
if exist "wheels\*.whl" (
    ".venv\Scripts\python.exe" -m pip --disable-pip-version-check install --no-index --find-links "wheels" -r "requirements.txt"
) else (
    ".venv\Scripts\python.exe" -m pip --disable-pip-version-check install -r "requirements.txt"
)
if errorlevel 1 goto :erro
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto :erro
".venv\Scripts\python.exe" -m scripts.local setup
if errorlevel 1 goto :erro
".venv\Scripts\python.exe" -m scripts.desktop install
if errorlevel 1 goto :erro
echo Instalacao concluida. Use o atalho FleetFlow na Area de Trabalho ou no menu Iniciar.
if not defined FLEETFLOW_NO_PAUSE pause
exit /b 0

:buscar_python
set "FLEETFLOW_PYTHON="
py -3.12-64 -c "import sys; assert sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32" >nul 2>&1
if not errorlevel 1 (
    set "FLEETFLOW_PYTHON=py -3.12-64"
    exit /b 0
)
python.exe -c "import sys; assert sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32" >nul 2>&1
if not errorlevel 1 (
    set "FLEETFLOW_PYTHON=python.exe"
    exit /b 0
)
if not exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" exit /b 1
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -c "import sys; assert sys.version_info[:2] == (3, 12) and sys.maxsize > 2**32" >nul 2>&1
if errorlevel 1 exit /b 1
set FLEETFLOW_PYTHON="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
exit /b 0

:erro
echo A instalacao nao foi concluida. Confira a mensagem acima e execute Instalar.bat novamente.
if not defined FLEETFLOW_NO_PAUSE pause
exit /b 1
