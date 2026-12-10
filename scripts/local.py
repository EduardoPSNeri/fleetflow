"""Configuração e execução do pacote local de atendimento."""
import argparse
import os
import secrets
import sqlite3
import sys
import time
import webbrowser
from contextlib import closing
from datetime import datetime
from getpass import getpass
from pathlib import Path
from threading import Thread

HOST = "127.0.0.1"
PORT = 8000


def configure():
    folder = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "FleetFlow"
    os.environ["FLEETFLOW_DB"] = str(folder / "fleetflow.db")
    os.environ["FLEETFLOW_DEMO"] = "0"
    return folder


def has_admin(db):
    return db.execute("SELECT 1 FROM usuarios WHERE perfil = 'administrador' LIMIT 1").fetchone() is not None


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
    password = getpass("Senha do administrador (mínimo de 12 caracteres): ")
    if password != getpass("Confirme a senha: "):
        raise ValueError("As senhas não coincidem.")

    if not 1 <= len(username) <= 100 or not 12 <= len(password) <= 128:
        raise ValueError("Use um nome de até 100 caracteres e uma senha de 12 a 128 caracteres.")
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
    dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise ValueError("A interface compilada está ausente. Extraia o pacote Windows novamente.")
    from app.database import database

    with closing(database.conectar()) as db:
        if not has_admin(db):
            raise ValueError("Conclua a criação do administrador em Instalar.bat.")

    server = uvicorn.Server(uvicorn.Config("app.main:app", host=HOST, port=PORT, proxy_headers=False))

    def open_when_ready():
        for _ in range(200):
            if server.started:
                webbrowser.open(f"http://{HOST}:{PORT}/")
                return
            time.sleep(0.1)

    if not os.environ.get("FLEETFLOW_NO_BROWSER"):
        Thread(target=open_when_ready, daemon=True).start()
    print(f"FleetFlow local em http://{HOST}:{PORT}/. Use Ctrl+C para encerrar.", flush=True)
    server.run()
    if not server.started:
        raise ValueError("Falha ao iniciar o servidor local.")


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
    except (OSError, ValueError, sqlite3.Error, EOFError) as exc:
        print(f"FleetFlow: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
