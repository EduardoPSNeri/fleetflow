"""Comandos locais de administração do FleetFlow."""
import argparse
import os
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory

from app import auth
from app.database import database
from app.routers.inspecoes import init_inspections


def seed(path: Path):
    """Cria atomicamente um banco novo sem abrir a base operacional."""
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    with TemporaryDirectory(dir=path.parent) as directory:
        temporary = Path(directory) / "demo.db"
        original = database.CAMINHO_BANCO
        database.CAMINHO_BANCO = temporary
        try:
            database.inicializar_banco()
            auth.init_auth()
            init_inspections()
            password = getpass("Defina a senha demonstrativa (mín. 6 caracteres): ")
            auth.create_user("demo", password, "gestor")
            fill_demo()
        finally:
            database.CAMINHO_BANCO = original
        os.link(temporary, path)


def fill_demo():
    today = date.today()
    brands = [("Fiat", "Strada"), ("Renault", "Master"), ("Volkswagen", "Saveiro"),
              ("Ford", "Ranger"), ("Mercedes-Benz", "Sprinter")]
    with database.transacao() as db:
        for index in range(1, 21):
            db.execute("INSERT INTO motoristas VALUES (?, ?, ?, ?, ?, ?)",
                       (index, f"Condutor Demo {index:02}", f"{index:011}", f"{index:010}", "B", index < 19))
        for index in range(1, 31):
            brand, model = brands[(index - 1) % len(brands)]
            km = 20000 + index * 1100
            db.execute("INSERT INTO veiculos VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (index, index, f"DEM{index:04}", brand, model, km, index < 29))
            for month in range(3, 0, -1):
                day = (today - timedelta(days=month * 28 + index % 12)).isoformat()
                liters = 29 + index % 20
                cost = round(liters * 5.69, 2)
                db.execute("""
                    INSERT INTO abastecimentos
                    (veiculo_id, data, km, combustivel, valor_litro, quantidade_litro,
                     valor_total, media_consumo, custo_por_km)
                    VALUES (?, ?, ?, 'Gasolina', 5.69, ?, ?, ?, ?)
                """, (index, day, km - month * 360, liters, cost,
                      360 / liters if month < 3 else None, cost / 360 if month > 1 else None))
                trip_km = km - month * 360 + 10
                db.execute("""
                    INSERT INTO diario_bordo
                    (veiculo_id, motorista_id, data, hora_saida, km_saida, hora_chegada, km_chegada)
                    VALUES (?, ?, ?, '08:00', ?, '10:30', ?)
                """, (index, (index - 1) % 18 + 1, day, trip_km, trip_km + 140))
            db.execute("""
                INSERT INTO manutencoes (veiculo_id, tipo, descricao, data, km, valor, proximo_km)
                VALUES (?, 'Preventiva', 'Revisão programada', ?, ?, ?, ?)
            """, (index, today.isoformat(), km - 950, 345 + index * 13, km + (index % 9 - 2) * 220))
            db.execute("""
                INSERT INTO trocas_oleo (veiculo_id, data, km, tipo_oleo, proxima_troca_km, valor)
                VALUES (?, ?, ?, '5W30', ?, ?)
            """, (index, today.isoformat(), km - 9850, km + 150 - index * 12, 180 + index * 7))

            db.execute(
                "INSERT INTO documentos(veiculo_id, tipo, referencia, vencimento) VALUES (?, ?, ?, ?)",
                (index, "Licenciamento", f"Demo {index:02}", (today + timedelta(days=index * 3 - 12)).isoformat()),
            )

            db.execute("""
                INSERT INTO checklists (veiculo_id, data, etapa, pneus, freios, iluminacao,
                                        oleo, equipamentos, observacoes)
                VALUES (?, ?, 'Antes da viagem', ?, 'Regular', 'Regular',
                        'Regular', 'Regular', ?)
            """, (index, today.isoformat(), "Irregular" if index % 5 == 0 else "Regular",
                  "Desgaste identificado no pneu." if index % 5 == 0 else ""))


def backup(destination: Path):
    source = database.CAMINHO_BANCO.resolve(strict=True)
    with TemporaryDirectory(dir=destination.parent) as directory:
        temporary = Path(directory) / "backup.db"
        with (
            closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as db,
            closing(sqlite3.connect(temporary)) as copy,
        ):
            db.backup(copy)
            if copy.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("O backup não passou na verificação de integridade.")
        temporary.chmod(0o600)
        os.link(temporary, destination)


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    new_user = commands.add_parser("usuario")
    new_user.add_argument("login")
    new_user.add_argument("perfil", choices=auth.ROLES)
    commands.add_parser("demo").add_argument("arquivo", type=Path)
    commands.add_parser("backup").add_argument("arquivo", type=Path)
    args = parser.parse_args()
    if args.command == "usuario":
        database.inicializar_banco()
        auth.init_auth()
        auth.create_user(args.login, getpass(), args.perfil)
    elif args.command == "demo":
        seed(args.arquivo)
    else:
        backup(args.arquivo)


if __name__ == "__main__":
    main()
