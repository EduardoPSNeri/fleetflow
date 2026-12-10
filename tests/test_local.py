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
