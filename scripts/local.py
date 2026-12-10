"""Configuração e execução do pacote local de atendimento."""
import argparse
import hmac
import os
import secrets
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from getpass import getpass as hidden_getpass
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8000
INSTALLATION = Path(__file__).resolve().parents[1]
CONTROL_PATH = "/_fleetflow/desktop"
CONTROL_TOKEN_ENV = "FLEETFLOW_DESKTOP_TOKEN"


def configure():
    folder = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "FleetFlow"
    os.environ["FLEETFLOW_DB"] = str(folder / "fleetflow.db")
    os.environ["FLEETFLOW_DEMO"] = "0"
    return folder


def has_admin(db):
    return db.execute("SELECT 1 FROM usuarios WHERE perfil = 'administrador' LIMIT 1").fetchone() is not None


def masked_input(prompt, read_char, output):
    print(prompt, end="", file=output, flush=True)
    chars = []
    try:
        while True:
            char = read_char()
            if char in ("\r", "\n"):
                return "".join(chars)
            if char == "\x03":
                raise KeyboardInterrupt
            if char in ("\x00", "\xe0"):
                read_char()
                continue
            if char == "\b" and chars:
                chars.pop()
                print("\b \b", end="", file=output, flush=True)
            elif char.isprintable():
                chars.append(char)
                print("*", end="", file=output, flush=True)
    finally:
        print(file=output, flush=True)


def getpass(prompt):
    if os.name == "nt" and sys.stdin.isatty() and sys.stderr.isatty():
        from msvcrt import getwch

        return masked_input(prompt, getwch, sys.stderr)
    return hidden_getpass(prompt)


def read_admin_password():
    password = getpass("Senha do administrador (mínimo de 6 caracteres): ")
    if not 6 <= len(password) <= 128 or not password.strip():
        raise ValueError("Digite uma senha de 6 a 128 caracteres.")
    confirmation = getpass("Confirme a senha: ")
    if not confirmation:
        raise ValueError("Digite a senha novamente no campo de confirmação.")
    if password != confirmation:
        raise ValueError("As senhas não coincidem.")
    return password


def setup(folder):
    from app import auth
    from app.database import database
    from app.routers.inspecoes import init_inspections

    folder.mkdir(parents=True, exist_ok=True)
    database.inicializar_banco()
    auth.init_auth()
    init_inspections()
    with closing(database.conectar()) as db:
        if has_admin(db):
            print(f"Instalação existente preservada em {folder}.")
            return

    username = input("Nome do administrador [admin]: ").strip() or "admin"
    if len(username) > 100:
        raise ValueError("Use um nome de até 100 caracteres.")
    password = read_admin_password()
    encoded = auth.password_hash(password)
    with database.transacao() as db:
        if not has_admin(db):
            db.execute("INSERT INTO usuarios(login, senha, perfil) VALUES (?, ?, 'administrador')",
                       (username.casefold(), encoded))
    print(f"Instalação operacional em {folder}.")


def serve(folder):
    import uvicorn

    if not (folder / "fleetflow.db").is_file():
        raise ValueError("Execute Instalar.bat antes de iniciar.")
    dist = INSTALLATION / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise ValueError("A interface compilada está ausente. Extraia o pacote Windows novamente.")
    from app.database import database

    with closing(database.conectar()) as db:
        if not has_admin(db):
            raise ValueError("Conclua a criação do administrador em Instalar.bat.")

    token = os.environ.get(CONTROL_TOKEN_ENV)
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(
        app, host=HOST, port=PORT, proxy_headers=False, access_log=not token,
    ))
    if token:
        register_desktop_controls(app, server, token)
    print(f"FleetFlow local em http://{HOST}:{PORT}/.", flush=True)
    server.run()
    if not server.started:
        raise ValueError("Falha ao iniciar o servidor local.")


def register_desktop_controls(app, server, token):
    from fastapi import APIRouter, Depends, Header, HTTPException

    router = APIRouter(include_in_schema=False)
    expected = f"Bearer {token}".encode()

    def authorize(authorization: str = Header(default="")):
        if not hmac.compare_digest(authorization.encode(), expected):
            raise HTTPException(status_code=404)

    @router.get(CONTROL_PATH, dependencies=[Depends(authorize)])
    def identify_server():
        return {"installation": str(INSTALLATION), "pid": os.getpid()}

    @router.delete(CONTROL_PATH, status_code=204, dependencies=[Depends(authorize)])
    def shut_down():
        server.should_exit = True

    # Os controles específicos do desktop precedem a montagem estática em "/".
    app.router.routes[:0] = router.routes


def make_backup(folder):
    from scripts.manage import backup

    destination_dir = folder / "backups"
    destination_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    destination = destination_dir / f"fleetflow-{timestamp}-{secrets.token_hex(3)}.db"
    backup(destination)
    print(f"Backup verificado em {destination}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("setup", "serve", "backup"))
    args = parser.parse_args()
    folder = configure()
    try:
        {"setup": setup, "serve": serve, "backup": make_backup}[args.action](folder)
    except KeyboardInterrupt:
        print("Operação cancelada.", file=sys.stderr)
        return 1
    except (OSError, ValueError, sqlite3.Error, EOFError) as exc:
        print(f"FleetFlow: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
