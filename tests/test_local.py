import sqlite3
from contextlib import closing

from app import auth
from app.database import database
from scripts import local


def test_setup_preserves_operational_database_and_creates_backup(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setenv("FLEETFLOW_DEMO", "1")
    folder = local.configure()
    assert local.os.environ["FLEETFLOW_DEMO"] == "0"
    monkeypatch.setattr(database, "CAMINHO_BANCO", folder / "fleetflow.db")
    monkeypatch.setattr("builtins.input", lambda _: "operacao")
    monkeypatch.setattr(local, "getpass", lambda _: "Adm123")
    local.setup(folder)
    with closing(database.conectar()) as db:
        assert db.execute("SELECT COUNT(*) FROM veiculos").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM motoristas").fetchone() == (0,)
    auth.create_user("outro", "senha-exclusiva-teste", "gestor")

    def unexpected_prompt(_):
        raise AssertionError("Uma reinstalação não deve solicitar credenciais.")

    monkeypatch.setattr("builtins.input", unexpected_prompt)
    local.setup(folder)
    local.make_backup(folder)
    (copy,) = (folder / "backups").glob("fleetflow-*.db")
    with closing(sqlite3.connect(copy)) as db:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("SELECT login, perfil FROM usuarios ORDER BY id").fetchall() == [
            ("operacao", "administrador"), ("outro", "gestor"),
        ]


def test_masked_input_handles_typing_backspace_and_navigation():
    from io import StringIO

    keys = iter("Adm12x\b\xe0K3\r")
    display = StringIO()
    assert local.masked_input("Senha: ", keys.__next__, display) == "Adm123"
    assert display.getvalue() == "Senha: ******\b \b*\n"


def test_blank_password_and_confirmation_get_specific_errors(monkeypatch):
    import pytest

    for entries, message in [
        ([""], "Digite uma senha"),
        (["Adm123", ""], "campo de confirmação"),
        (["Adm123", "Adm124"], "não coincidem"),
    ]:
        answers = iter(entries)
        monkeypatch.setattr(local, "getpass", lambda _, answers=answers: next(answers))
        with pytest.raises(ValueError, match=message):
            local.read_admin_password()


def test_existing_accounts_are_preserved_during_upgrade(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "CAMINHO_BANCO", tmp_path / "legado.db")
    with closing(database.conectar()) as db, db:
        db.execute("CREATE TABLE usuarios (id INTEGER PRIMARY KEY, login TEXT, senha TEXT, perfil TEXT)")
        db.execute("INSERT INTO usuarios VALUES (7, 'gestor', 'hash-legado', 'gestor')")
    auth.init_auth()
    auth.init_auth()
    with closing(database.conectar()) as db:
        assert db.execute("SELECT id, login, senha, perfil, ativo FROM usuarios").fetchall() == [
            (7, "gestor", "hash-legado", "gestor", 1),
        ]


def test_desktop_controls_precede_static_files_and_require_token(tmp_path):
    from types import SimpleNamespace

    from fastapi import FastAPI
    from fastapi.staticfiles import StaticFiles
    from fastapi.testclient import TestClient

    app = FastAPI()
    app.mount("/", StaticFiles(directory=tmp_path))
    server = SimpleNamespace(should_exit=False)
    local.register_desktop_controls(app, server, "test-token")
    with TestClient(app) as client:
        path = local.CONTROL_PATH
        headers = {"Authorization": "Bearer test-token"}
        assert path not in client.get("/openapi.json").json()["paths"]
        assert client.get(path).status_code == 404
        assert client.delete(path, headers={"Authorization": "Bearer wrong-token"}).status_code == 404
        assert not server.should_exit
        assert client.get(path, headers=headers).json()["installation"] == str(local.INSTALLATION)
        assert client.delete(path, headers=headers).status_code == 204
        assert server.should_exit


def test_desktop_uses_browser_app_window_with_its_own_profile(tmp_path, monkeypatch):
    from pathlib import Path
    from unittest.mock import Mock

    from scripts import desktop

    browser = Path("Microsoft") / "Edge" / "Application" / "msedge.exe"
    monkeypatch.delenv("FLEETFLOW_NO_BROWSER", raising=False)
    monkeypatch.setattr(desktop, "find_browser", lambda: browser)
    launch = Mock()
    monkeypatch.setattr(desktop.subprocess, "Popen", launch)

    desktop.open_window(tmp_path)
    assert launch.call_args.args[0] == [
        str(browser), f"--user-data-dir={tmp_path / 'janela' / 'msedge'}",
        "--no-first-run", "--app=http://127.0.0.1:8000/",
    ]
