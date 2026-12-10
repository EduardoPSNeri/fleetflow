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
    monkeypatch.setattr(local, "getpass", lambda _: "senha-exclusiva-teste")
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
