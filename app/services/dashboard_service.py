from collections import Counter
from contextlib import closing

from app.database.database import conectar
from app.repositories import dashboard_repository as repo
from app.services.manutencao_service import listar_alertas_manutencao
from app.services.troca_oleo_service import listar_alertas_troca_oleo


def contar_alertas(alertas):
    status = Counter(alerta["status"] for alerta in alertas)
    return {"ok": status["OK"], "proximos": status["Próximo"], "vencidos": status["Vencida"]}


def resumo_dashboard():
    with closing(conectar()) as db:
        db.execute("BEGIN")
        veiculos, ativos, inativos, motoristas = repo.consultar_indicadores(db)
        categorias = repo.consultar_custos_por_categoria(db)
        abastecimentos, combustivel = categorias.get("Combustível", (0, 0))
        manutencoes, manutencao = categorias.get("Manutenção", (0, 0))
        trocas, oleo = categorias.get("Troca de óleo", (0, 0))
        custo_total = round(combustivel + manutencao + oleo, 2)
        ranking = [
            {"placa": placa, "custo_total": custo} for placa, custo in repo.consultar_ranking(db)
        ]
        consumos = [
            {"placa": placa, "media_consumo": round(media, 2) if media is not None else None}
            for placa, media in repo.consultar_consumo(db)
        ]
        com_consumo = [item for item in consumos if item["media_consumo"] is not None]

        return {
            "total_veiculos": veiculos,
            "veiculos_ativos": ativos,
            "veiculos_inativos": inativos,
            "total_motoristas": motoristas,
            "total_abastecimentos": abastecimentos,
            "total_gasto_combustivel": combustivel,
            "total_manutencoes": manutencoes,
            "total_gasto_manutencoes": manutencao,
            "total_trocas_oleo": trocas,
            "total_gasto_trocas_oleo": oleo,
            "custo_total_frota": custo_total,
            "custo_medio_por_veiculo": round(custo_total / veiculos, 2) if veiculos else 0,
            "media_consumo_por_veiculo": consumos,
            "melhor_consumo": com_consumo[0] if com_consumo else None,
            "pior_consumo": com_consumo[-1] if com_consumo else None,
            "alertas_manutencao": contar_alertas(listar_alertas_manutencao(db)),
            "alertas_troca_oleo": contar_alertas(listar_alertas_troca_oleo(db)),
            "alertas_documentos": repo.consultar_documentos(db),
            "manutencoes_por_veiculo": [
                {"placa": placa, "total_manutencoes": total}
                for placa, total in repo.consultar_manutencoes(db)
            ],
            "veiculo_maior_custo": ranking[0] if ranking else None,
            "ranking_custos": ranking,
            "operacao": repo.consultar_operacao(db),
            "evolucao_custos": repo.consultar_evolucao(db),
            "despesas_recentes": repo.consultar_despesas_recentes(db),
        }
