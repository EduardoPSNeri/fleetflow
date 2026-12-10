"""Atalhos, janela de aplicativo e ciclo de vida do FleetFlow local no Windows."""

import argparse
import ctypes
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from secrets import token_urlsafe

from scripts.local import (
    CONTROL_PATH,
    CONTROL_TOKEN_ENV,
    HOST,
    INSTALLATION,
    PORT,
    configure,
)

URL = f"http://{HOST}:{PORT}/"
BACKGROUND = 0x08000000  # CREATE_NO_WINDOW
STARTUP_TIMEOUT = 20
TOKEN_FILE = "desktop.token"
LOG_FILE = "servidor.log"
BROWSERS = (
    Path("Microsoft/Edge/Application/msedge.exe"),
    Path("Google/Chrome/Application/chrome.exe"),
)


@contextmanager
def serialize_launches(folder):
    from msvcrt import LK_NBLCK, LK_UNLCK, locking

    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "desktop.lock").open("a+b") as lock:
        deadline = time.monotonic() + 2 * STARTUP_TIMEOUT + 5
        while True:
            try:
                locking(lock.fileno(), LK_NBLCK, 1)
                break
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise ValueError("Outra abertura do FleetFlow está em andamento.") from exc
                time.sleep(0.2)
        try:
            yield
        finally:
            locking(lock.fileno(), LK_UNLCK, 1)


def token_for(folder):
    try:
        return (folder / TOKEN_FILE).read_text(encoding="ascii").strip()
    except FileNotFoundError:
        return ""


def call_control(token, method="GET"):
    if not token:
        return None
    connection = http.client.HTTPConnection(HOST, PORT, timeout=0.75)
    try:
        connection.request(method, CONTROL_PATH, headers={"Authorization": f"Bearer {token}"})
        response = connection.getresponse()
        if method == "DELETE":
            return response.status == 204
        if response.status == 200:
            info = json.loads(response.read(8192))
            if isinstance(info, dict) and isinstance(info.get("installation"), str):
                return info
    except (OSError, ValueError, http.client.HTTPException):
        return None
    finally:
        connection.close()
    return None


def port_in_use():
    try:
        with socket.create_connection((HOST, PORT), timeout=0.5):
            return True
    except OSError:
        return False


def stop_server(token):
    if not call_control(token, "DELETE"):
        raise ValueError("O servidor local não confirmou o pedido de encerramento.")
    deadline = time.monotonic() + STARTUP_TIMEOUT
    while time.monotonic() < deadline:
        if not port_in_use():
            return
        time.sleep(0.2)
    raise ValueError("O servidor local ainda está encerrando. Tente novamente em alguns segundos.")


def ensure_server(folder, *, restart=False):
    token = token_for(folder)
    running = call_control(token)
    if running:
        if restart:
            stop_server(token)
        elif Path(running["installation"]).resolve() == INSTALLATION:
            return
        else:
            raise ValueError("Outra instalação do FleetFlow está ativa. Execute Instalar.bat na versão que deseja usar.")

    if port_in_use():
        raise ValueError(f"A porta {PORT} está ocupada. Feche a instância anterior ou o programa que está usando a porta.")

    if not token:
        token = token_urlsafe(32)
        temporary = (folder / TOKEN_FILE).with_suffix(".tmp")
        temporary.write_text(token, encoding="ascii")
        temporary.replace(folder / TOKEN_FILE)
    log = folder / LOG_FILE
    with log.open("ab") as output:
        process = subprocess.Popen(
            [str(Path(sys.executable).with_name("python.exe")), "-u", "-m", "scripts.local", "serve"],
            cwd=INSTALLATION, env={**os.environ, CONTROL_TOKEN_ENV: token},
            stdin=subprocess.DEVNULL, stdout=output, stderr=output, creationflags=BACKGROUND,
        )

    deadline = time.monotonic() + STARTUP_TIMEOUT
    while time.monotonic() < deadline:
        if running := call_control(token):
            if Path(running["installation"]).resolve() == INSTALLATION:
                return
            raise ValueError("Outra instalação do FleetFlow iniciou antes desta. Tente novamente.")
        if process.poll() is not None:
            break
        time.sleep(0.2)
    raise ValueError(f"O servidor não iniciou. Consulte o registro em {log}.")


def find_browser():
    roots = [Path(value) for name in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")
             if (value := os.environ.get(name))]
    for relative in BROWSERS:
        for root in roots:
            candidate = root / relative
            if candidate.is_file():
                return candidate
        if executable := shutil.which(relative.name):
            return Path(executable)
    raise ValueError("Instale o Microsoft Edge ou o Google Chrome para abrir a janela do FleetFlow.")


def open_window(folder):
    if os.environ.get("FLEETFLOW_NO_BROWSER"):
        return
    browser = find_browser()
    profile = folder / "janela" / browser.stem
    subprocess.Popen(
        [str(browser), f"--user-data-dir={profile}", "--no-first-run", f"--app={URL}"],
        cwd=INSTALLATION, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=BACKGROUND,
    )


def create_shortcuts():
    launcher = Path(sys.executable).with_name("pythonw.exe")
    icon = INSTALLATION / "frontend" / "dist" / "fleetflow.ico"
    if not launcher.is_file():
        raise ValueError("Repare o ambiente Python para criar o atalho FleetFlow.")
    if not icon.is_file():
        raise ValueError("O ícone está ausente. Extraia novamente o pacote Windows.")
    command = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$directories = @(
    $env:FLEETFLOW_SHORTCUT_FOLDER
    $shell.SpecialFolders.Item('Desktop')
    $shell.SpecialFolders.Item('Programs')
)
foreach ($directory in $directories) {
    $shortcut = $shell.CreateShortcut((Join-Path $directory 'FleetFlow.lnk'))
    $shortcut.TargetPath = $env:FLEETFLOW_SHORTCUT_TARGET
    $shortcut.Arguments = '-m scripts.desktop open'
    $shortcut.WorkingDirectory = $env:FLEETFLOW_SHORTCUT_FOLDER
    $shortcut.Description = 'Abrir FleetFlow'
    $shortcut.IconLocation = $env:FLEETFLOW_SHORTCUT_ICON + ',0'
    $shortcut.Save()
}
"""
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
        env={**os.environ, "FLEETFLOW_SHORTCUT_TARGET": str(launcher),
             "FLEETFLOW_SHORTCUT_FOLDER": str(INSTALLATION), "FLEETFLOW_SHORTCUT_ICON": str(icon)},
        check=True,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("install", "open", "stop"))
    action = parser.parse_args().action
    try:
        if os.name != "nt":
            raise ValueError("Este iniciador é destinado ao Windows.")
        folder = configure()
        with serialize_launches(folder):
            if action == "stop":
                token = token_for(folder)
                if call_control(token):
                    stop_server(token)
                    print("Servidor local do FleetFlow encerrado.")
                else:
                    print("Nenhum servidor gerenciado do FleetFlow está ativo.")
                return 0
            if not (folder / "fleetflow.db").is_file():
                raise ValueError("Execute Instalar.bat antes de abrir o FleetFlow.")
            ensure_server(folder, restart=action == "install")
            if action == "install":
                create_shortcuts()
        open_window(folder)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        if sys.stderr is None:
            ctypes.windll.user32.MessageBoxW(None, str(exc), "FleetFlow", 0x10)
        else:
            print(f"FleetFlow: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
