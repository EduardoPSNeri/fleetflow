from contextlib import closing

from app.database.database import conectar, transacao
import sqlite3 
    
def adicionar_veiculo_banco(numero_frota, placa, marca, modelo, km, ativo, *, conexao=None):
    if conexao is None:
        with transacao() as conexao:
            return adicionar_veiculo_banco(numero_frota, placa, marca, modelo, km, ativo, conexao=conexao)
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
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM veiculos
    """)

    veiculos = cursor.fetchall()

    conexao.close()

    return veiculos


def buscar_ultimo_numero_frota_banco(*, conexao=None):
    if conexao is None:
        with closing(conectar()) as conexao:
            return buscar_ultimo_numero_frota_banco(conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT MAX(numero_frota)
        FROM veiculos
    """)

    resultado = cursor.fetchone()


    return resultado[0]


def buscar_placa_banco(placa, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as conexao:
            return buscar_placa_banco(placa, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM veiculos
        WHERE placa = ?
    """, (placa,))

    veiculo = cursor.fetchone()


    return veiculo


def atualizar_km_banco(placa, novo_km, *, conexao=None):
    if conexao is None:
        with transacao() as conexao:
            return atualizar_km_banco(placa, novo_km, conexao=conexao)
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



def atualizar_identificacao_banco(placa: str, marca: str, modelo: str) -> bool:
    with transacao() as conexao:
        result = conexao.execute(
            "UPDATE veiculos SET marca = ?, modelo = ? WHERE placa = ?",
            (marca, modelo, placa),
        )
        return result.rowcount == 1
