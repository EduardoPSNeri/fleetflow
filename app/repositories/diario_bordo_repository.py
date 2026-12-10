from contextlib import closing

from app.database.database import conectar, transacao


def adicionar_saida_banco(
    veiculo_id,
    motorista_id,
    data,
    hora_saida,
    km_saida, *, conexao=None):
    if conexao is None:
        with transacao() as db:
            return adicionar_saida_banco(veiculo_id, motorista_id, data, hora_saida, km_saida, conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO diario_bordo (
            veiculo_id,
            motorista_id,
            data,
            hora_saida,
            km_saida,
            hora_chegada,
            km_chegada
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        veiculo_id,
        motorista_id,
        data,
        hora_saida,
        km_saida,
        None,
        None
    ))


def buscar_diario_aberto_banco(veiculo_id, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as db:
            return buscar_diario_aberto_banco(veiculo_id, conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM diario_bordo
        WHERE veiculo_id = ?
        AND hora_chegada IS NULL
        ORDER BY id DESC
        LIMIT 1
    """, (veiculo_id,))

    diario = cursor.fetchone()


    return diario


def finalizar_diario_banco(
    diario_id,
    hora_chegada,
    km_chegada, *, conexao=None):
    if conexao is None:
        with transacao() as db:
            return finalizar_diario_banco(diario_id, hora_chegada, km_chegada, conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE diario_bordo
        SET hora_chegada = ?,
            km_chegada = ?
        WHERE id = ?
    """, (
        hora_chegada,
        km_chegada,
        diario_id
    ))


def listar_diarios_banco(veiculo_id=None, motorista_id=None):
    filtros = []
    parametros = []
    if veiculo_id is not None:
        filtros.append("veiculo_id = ?")
        parametros.append(veiculo_id)
    if motorista_id is not None:
        filtros.append("motorista_id = ?")
        parametros.append(motorista_id)
    consulta = "SELECT * FROM diario_bordo"
    if filtros:
        consulta += " WHERE " + " AND ".join(filtros)
    with closing(conectar()) as db:
        return db.execute(consulta + " ORDER BY id", parametros).fetchall()


def buscar_diario_aberto_motorista_banco(motorista_id, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as db:
            return buscar_diario_aberto_motorista_banco(motorista_id, conexao=db)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM diario_bordo
        WHERE motorista_id = ?
        AND hora_chegada IS NULL
        ORDER BY id DESC
        LIMIT 1
    """, (motorista_id,))

    diario = cursor.fetchone()


    return diario



