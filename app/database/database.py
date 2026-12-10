import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
CAMINHO_BANCO = Path(os.getenv("FLEETFLOW_DB", BASE_DIR / "fleetflow.db"))


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def inicializar_banco():
    """Cria as estruturas operacionais sem regravar os dados existentes."""
    with closing(conectar()) as db:
        db.executescript("""
            BEGIN IMMEDIATE;

            CREATE TABLE IF NOT EXISTS veiculos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_frota INTEGER UNIQUE,
                placa TEXT UNIQUE,
                marca TEXT,
                modelo TEXT,
                km REAL,
                ativo INTEGER
            );

            CREATE TABLE IF NOT EXISTS veiculo_combustiveis (
                veiculo_id INTEGER NOT NULL REFERENCES veiculos(id),
                combustivel TEXT NOT NULL,
                PRIMARY KEY (veiculo_id, combustivel)
            );

            CREATE TABLE IF NOT EXISTS abastecimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                veiculo_id INTEGER,
                data TEXT,
                km REAL,
                combustivel TEXT,
                valor_litro REAL,
                quantidade_litro REAL,
                valor_total REAL,
                media_consumo REAL,
                custo_por_km REAL,

                FOREIGN KEY (veiculo_id) REFERENCES veiculos(id)
            );

            CREATE TABLE IF NOT EXISTS motoristas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                cpf TEXT UNIQUE,
                cnh TEXT,
                categoria_cnh TEXT,
                ativo INTEGER
            );

            CREATE TABLE IF NOT EXISTS diario_bordo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                veiculo_id INTEGER,
                motorista_id INTEGER,
                data TEXT,
                hora_saida TEXT,
                km_saida REAL,
                hora_chegada TEXT,
                km_chegada REAL,

                FOREIGN KEY (veiculo_id) REFERENCES veiculos(id),
                FOREIGN KEY (motorista_id) REFERENCES motoristas(id)
            );

            CREATE TABLE IF NOT EXISTS manutencoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                veiculo_id INTEGER,
                tipo TEXT,
                descricao TEXT,
                data TEXT,
                km REAL,
                valor REAL,
                proximo_km REAL,

                FOREIGN KEY (veiculo_id) REFERENCES veiculos(id)
            );

            CREATE TABLE IF NOT EXISTS trocas_oleo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                veiculo_id INTEGER,
                data TEXT,
                km REAL,
                tipo_oleo TEXT,
                proxima_troca_km REAL,
                valor REAL,

                FOREIGN KEY (veiculo_id) REFERENCES veiculos(id)
            );

            CREATE VIEW IF NOT EXISTS custos_operacionais AS
                SELECT veiculo_id, data, 'Combustível' AS categoria, valor_total AS valor
                FROM abastecimentos
                UNION ALL SELECT veiculo_id, data, 'Manutenção', valor FROM manutencoes
                UNION ALL SELECT veiculo_id, data, 'Troca de óleo', valor FROM trocas_oleo;
            CREATE INDEX IF NOT EXISTS idx_abastecimentos_veiculo ON abastecimentos(veiculo_id, id);
            CREATE INDEX IF NOT EXISTS idx_manutencoes_veiculo ON manutencoes(veiculo_id, id);
            CREATE INDEX IF NOT EXISTS idx_trocas_oleo_veiculo ON trocas_oleo(veiculo_id, id);
            CREATE INDEX IF NOT EXISTS idx_diario_aberto_veiculo ON diario_bordo(veiculo_id)
                WHERE hora_chegada IS NULL;
            CREATE INDEX IF NOT EXISTS idx_diario_aberto_motorista ON diario_bordo(motorista_id)
                WHERE hora_chegada IS NULL;
            CREATE INDEX IF NOT EXISTS idx_diario_veiculo ON diario_bordo(veiculo_id, id);
            CREATE INDEX IF NOT EXISTS idx_diario_motorista ON diario_bordo(motorista_id, id);

            COMMIT;
        """)


@contextmanager
def transacao():
    """Serializa a validação e a escrita de uma operação de negócio."""
    with closing(conectar()) as conexao, conexao:
        conexao.execute("BEGIN IMMEDIATE")
        yield conexao
