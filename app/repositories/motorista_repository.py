from contextlib import closing

from app.database.database import conectar, transacao


def adicionar_motorista_banco(nome, cpf, cnh, categoria_cnh, ativo, *, conexao=None):
    if conexao is None:
        with transacao() as conexao:
            return adicionar_motorista_banco(nome, cpf, cnh, categoria_cnh, ativo, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO motoristas (
            nome,
            cpf,
            cnh,
            categoria_cnh,
            ativo
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        nome,
        cpf,
        cnh,
        categoria_cnh,
        ativo
    ))


def buscar_cpf_banco(cpf, *, conexao=None):
    if conexao is None:
        with closing(conectar()) as conexao:
            return buscar_cpf_banco(cpf, conexao=conexao)
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM motoristas
        WHERE cpf = ?
    """, (cpf,))

    motorista = cursor.fetchone()


    return motorista


def listar_motoristas_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT * FROM motoristas
    """)

    motoristas = cursor.fetchall()

    conexao.close()

    return motoristas


def atualizar_status_motorista_banco(cpf, ativo):
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE motoristas
        SET ativo = ?
        WHERE cpf = ?
    """, (ativo, cpf))

    conexao.commit()
    conexao.close()


def atualizar_identificacao_banco(cpf: str, nome: str, cnh: str, categoria: str) -> bool:
    with transacao() as conexao:
        result = conexao.execute(
            "UPDATE motoristas SET nome = ?, cnh = ?, categoria_cnh = ? WHERE cpf = ?",
            (nome, cnh, categoria, cpf),
        )
        return result.rowcount == 1
