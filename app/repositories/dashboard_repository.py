def consultar_indicadores(db):
    return db.execute("""
        WITH frota AS (
            SELECT COUNT(*) AS total,
                   COUNT(CASE WHEN ativo = 1 THEN 1 END) AS ativos,
                   COUNT(CASE WHEN ativo = 0 THEN 1 END) AS inativos
            FROM veiculos
        )
        SELECT total, ativos, inativos, (SELECT COUNT(*) FROM motoristas)
        FROM frota
    """).fetchone()


def consultar_custos_por_categoria(db):
    return {
        categoria: (quantidade, total)
        for categoria, quantidade, total in db.execute("""
            SELECT categoria, COUNT(*), COALESCE(ROUND(SUM(valor), 2), 0)
            FROM custos_operacionais GROUP BY categoria
        """)
    }


def consultar_ranking(db):
    return db.execute("""
        SELECT v.placa, COALESCE(ROUND(SUM(c.valor), 2), 0) AS total
        FROM veiculos v LEFT JOIN custos_operacionais c ON c.veiculo_id = v.id
        GROUP BY v.id, v.placa ORDER BY total DESC, v.placa
    """)


def consultar_manutencoes(db):
    return db.execute("""
        SELECT v.placa, COUNT(m.id) AS total
        FROM veiculos v LEFT JOIN manutencoes m ON m.veiculo_id = v.id
        GROUP BY v.id, v.placa ORDER BY total DESC, v.placa
    """)


def consultar_consumo(db):
    return db.execute("""
        SELECT v.placa, AVG(a.media_consumo) AS media
        FROM veiculos v LEFT JOIN abastecimentos a ON a.veiculo_id = v.id
        GROUP BY v.id, v.placa ORDER BY media DESC, v.placa
    """)


def consultar_operacao(db):
    em_viagem, disponiveis = db.execute("""
        WITH viagens AS (
            SELECT DISTINCT veiculo_id FROM diario_bordo WHERE hora_chegada IS NULL
        )
        SELECT COUNT(t.veiculo_id),
               COUNT(CASE WHEN v.ativo = 1 AND t.veiculo_id IS NULL THEN 1 END)
        FROM veiculos v LEFT JOIN viagens t ON t.veiculo_id = v.id
    """).fetchone()
    return {"em_viagem": em_viagem, "disponiveis": disponiveis}


def consultar_documentos(db):
    vencidos, proximos = db.execute("""
        SELECT COUNT(CASE WHEN vencimento < date('now') THEN 1 END),
               COUNT(CASE WHEN vencimento BETWEEN date('now') AND date('now', '+30 days') THEN 1 END)
        FROM documentos
    """).fetchone()
    return {"vencidos": vencidos, "proximos": proximos}


def consultar_evolucao(db):
    return [
        {"mes": mes, "categoria": categoria, "valor": valor}
        for mes, categoria, valor in db.execute("""
            SELECT substr(data, 1, 7) AS mes, categoria, COALESCE(ROUND(SUM(valor), 2), 0)
            FROM custos_operacionais
            WHERE data >= date('now', 'start of month', '-12 months')
            GROUP BY mes, categoria ORDER BY mes, categoria
        """)
    ]


def consultar_despesas_recentes(db):
    return [
        {"placa": placa, "data": data, "categoria": categoria, "valor": valor}
        for placa, data, categoria, valor in db.execute("""
            SELECT v.placa, c.data, c.categoria, c.valor
            FROM custos_operacionais c JOIN veiculos v ON v.id = c.veiculo_id
            ORDER BY c.data DESC, v.placa, c.categoria, c.valor LIMIT 5
        """)
    ]
