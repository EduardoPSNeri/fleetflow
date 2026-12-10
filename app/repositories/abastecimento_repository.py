from contextlib import closing

from app.database.database import conectar, transacao


def adicionar_abastecimento_banco(
    veiculo_id,
    data,
    km,
    combustivel,
    valor_litro,
    quantidade_litro,
    valor_total,
    media_consumo,
    custo_por_km, *, conexao=None):
    if conexao is None:
        with transacao() as conexao:
            return adicionar_abastecimento_banco(veiculo_id, data, km, combustivel, valor_litro, quantidade_litro, valor_total, media_consumo, custo_por_km, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO abastecimentos (
            veiculo_id,
            data,
            km,
            combustivel,
            valor_litro,
            quantidade_litro,
            valor_total,
            media_consumo,
            custo_por_km
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        veiculo_id,
        data,
        km,
        combustivel,
        valor_litro,
        quantidade_litro,
        valor_total,
        media_consumo,
        custo_por_km
    ))


def listar_abastecimentos_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM abastecimentos
    """)

    abastecimentos = cursor.fetchall()

    conexao.close()

    return abastecimentos


def buscar_ultimo_abastecimento_banco(veiculo_id, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as conexao:
            return buscar_ultimo_abastecimento_banco(veiculo_id, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM abastecimentos
        WHERE veiculo_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (veiculo_id,))

    abastecimento = cursor.fetchone()


    return abastecimento


def atualizar_custo_por_km_banco(abastecimento_id, custo_por_km, *, conexao=None):
    if conexao is None:
        with transacao() as conexao:
            return atualizar_custo_por_km_banco(abastecimento_id, custo_por_km, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE abastecimentos
        SET custo_por_km = ?
        WHERE id = ?
    """, (custo_por_km, abastecimento_id))


def abastecimentos_por_veiculo_banco(veiculo_id):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM abastecimentos
        WHERE veiculo_id = ?
        ORDER BY id
    """, (veiculo_id,))

    abastecimentos = cursor.fetchall()

    conexao.close()

    return abastecimentos




