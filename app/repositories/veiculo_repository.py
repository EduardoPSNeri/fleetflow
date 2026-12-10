import sqlite3
from contextlib import closing

from app.database.database import conectar, transacao


def adicionar_veiculo_banco(numero_frota, placa, marca, modelo, km, ativo, *, conexao=None):
    if conexao is None:
        with transacao() as db:
            return adicionar_veiculo_banco(numero_frota, placa, marca, modelo, km, ativo, conexao=db)
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            INSERT INTO veiculos (
                numero_frota,
                placa,
                marca,
                modelo,
                km,
                ativo
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            numero_frota,
            placa,
            marca,
            modelo,
            km,
            ativo
        ))


        return True

    except sqlite3.IntegrityError:
        return False



def listar_veiculos_banco():
    with closing(conectar()) as db:
        return db.execute(_CONSULTA_VEICULOS).fetchall()


_CONSULTA_VEICULOS = """
    SELECT v.*,
           (SELECT json_group_array(combustivel)
            FROM veiculo_combustiveis WHERE veiculo_id = v.id)
    FROM veiculos v
"""


def buscar_ultimo_numero_frota_banco(*, conexao=None):
    if conexao is None:
        with closing(conectar()) as db:
            return buscar_ultimo_numero_frota_banco(conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT MAX(numero_frota)
        FROM veiculos
    """)

    resultado = cursor.fetchone()


    return resultado[0]


def buscar_placa_banco(placa, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as db:
            return buscar_placa_banco(placa, conexao=db)
    return conexao.execute(_CONSULTA_VEICULOS + " WHERE v.placa = ?", (placa,)).fetchone()


def atualizar_km_banco(placa, novo_km, *, conexao=None):
    if conexao is None:
        with transacao() as db:
            return atualizar_km_banco(placa, novo_km, conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE veiculos
        SET km = ?
        WHERE placa = ?
    """, (novo_km, placa))


def atualizar_status_veiculo_banco(placa, ativo):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE veiculos
        SET ativo = ?
        WHERE placa = ?
    """, (ativo, placa))

    conexao.commit()
    conexao.close()



def substituir_combustiveis_banco(conexao, veiculo_id, combustiveis):
    conexao.execute("DELETE FROM veiculo_combustiveis WHERE veiculo_id = ?", (veiculo_id,))
    conexao.executemany(
        "INSERT INTO veiculo_combustiveis(veiculo_id, combustivel) VALUES (?, ?)",
        ((veiculo_id, combustivel) for combustivel in dict.fromkeys(combustiveis)),
    )


def atualizar_identificacao_banco(placa: str, marca: str, modelo: str, combustiveis=None) -> bool:
    with transacao() as conexao:
        result = conexao.execute(
            "UPDATE veiculos SET marca = ?, modelo = ? WHERE placa = ? RETURNING id",
            (marca, modelo, placa),
        ).fetchone()
        if result is None:
            return False
        if combustiveis is not None:
            substituir_combustiveis_banco(conexao, result[0], combustiveis)
        return True
