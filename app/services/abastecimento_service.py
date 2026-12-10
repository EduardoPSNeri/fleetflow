import json
from math import isfinite

from app.database.database import transacao
from app.models.abastecimento_model import validar_combustivel
from app.repositories.abastecimento_repository import (
    abastecimentos_por_veiculo_banco,
    adicionar_abastecimento_banco,
    atualizar_custo_por_km_banco,
    buscar_ultimo_abastecimento_banco,
    listar_abastecimentos_banco,
)
from app.repositories.veiculo_repository import (
    atualizar_km_banco,
    buscar_placa_banco,
)


def validar_valor_litro(valor_litro):
    if valor_litro <= 0:
        return False, "Valor do litro inválido"
    return True, "valor do litro válido"


def validar_quantidade_litro(quantidade_litro):
    if quantidade_litro <= 0:
        return False, "Quantidade de litros inválida"
    return True, "Quantidade de Litros valida"


def cadastrar_abastecimento(placa,data,km,combustivel,valor_litro,quantidade_litro):

    with transacao() as conexao:
        placa = placa.strip().upper()
        veiculo_encontrado = buscar_placa_banco(placa, conexao=conexao)

        if not veiculo_encontrado:
            return "Veículo não encontrado"

        veiculo_id = veiculo_encontrado[0]
        km_atual = veiculo_encontrado[5]

        valor_valido, mensagem = validar_valor_litro(valor_litro)

        if not valor_valido:
            return mensagem

        quantidade_valida, mensagem = validar_quantidade_litro(quantidade_litro)

        if not quantidade_valida:
            return mensagem
        combustivel_valido, mensagem = validar_combustivel(combustivel)

        if not combustivel_valido:
            return mensagem

        combustiveis_permitidos = json.loads(veiculo_encontrado[7])
        if combustiveis_permitidos and combustivel not in combustiveis_permitidos:
            return "Combustível incompatível com o cadastro do veículo"

        valor_total = valor_litro * quantidade_litro
        if not isfinite(valor_total):
            return "Valor total do abastecimento inválido"
        valor_total = round(valor_total, 2)

        ultimo_abastecimento = buscar_ultimo_abastecimento_banco(veiculo_id, conexao=conexao)
        if km < km_atual:
            return "KM de abastecimento inválido"


        media_consumo = None

        if ultimo_abastecimento is not None:
            ultimo_abastecimento_id = ultimo_abastecimento[0]
            ultimo_km = ultimo_abastecimento[3]
            ultimo_valor_total = ultimo_abastecimento[7]
        
            if km <= ultimo_km:
                return "KM de abastecimento inválido"
        
            distancia_percorrida = km - ultimo_km

            media_consumo = distancia_percorrida / quantidade_litro
        
            custo_por_km = ultimo_valor_total / distancia_percorrida
        
            if not isfinite(media_consumo) or not isfinite(custo_por_km):
                return "Indicadores do abastecimento inválidos"

            atualizar_custo_por_km_banco(ultimo_abastecimento_id,custo_por_km, conexao=conexao)
        

        adicionar_abastecimento_banco(
            veiculo_id,
            data,
            km,
            combustivel,
            valor_litro,
            quantidade_litro,
            valor_total,
            media_consumo,
            None,
            conexao=conexao
    )

        atualizar_km_banco(placa, km, conexao=conexao)

        return "Abastecimento cadastrado com sucesso"


def historico_abastecimento_veiculo(placa):
    veiculo = buscar_placa_banco(placa)

    if not veiculo:
        return "Veículo não encontrado"

    veiculo_id = veiculo[0]

    historico = abastecimentos_por_veiculo_banco(veiculo_id)

    if not historico:
        return []

    resultado = []

    for abastecimento in historico:
        resultado.append({
            "id": abastecimento[0],
            "veiculo_id": abastecimento[1],
            "data": abastecimento[2],
            "km": abastecimento[3],
            "combustivel": abastecimento[4],
            "valor_litro": abastecimento[5],
            "quantidade_litro": abastecimento[6],
            "valor_total": abastecimento[7],
            "media_consumo": abastecimento[8],
            "custo_por_km": abastecimento[9]
        })

    return resultado
   

def calcular_media_consumo_geral(historico):

    soma_medias = 0
    quantidade_medias = 0

    for abastecimento in historico:

        if abastecimento["media_consumo"] is not None:
            soma_medias += abastecimento["media_consumo"]
            quantidade_medias += 1

    if quantidade_medias == 0:
        return None

    return soma_medias / quantidade_medias

    
def calcular_total_gasto(historico):

    total = 0

    for abastecimento in historico:
        total += abastecimento["valor_total"]

    return total

    
def calcular_total_litros(historico):

    total = 0

    for abastecimento in historico:
        total += abastecimento["quantidade_litro"]

    return total
    
    
def quantidade_abastecimento(historico):
    total = len(historico)
    return total


def calcular_distancia_historico(historico):
    if len(historico) < 2:
        return None

    inicial_km = historico[0]["km"]
    ultimo_km = historico[-1]["km"]

    distancia_percorrida = ultimo_km - inicial_km

    return distancia_percorrida


def calcular_media_custo_por_km(historico):

    soma_custos = 0
    quantidade = 0

    for abastecimento in historico:

        if abastecimento["custo_por_km"] is not None:
            soma_custos += abastecimento["custo_por_km"]
            quantidade += 1

    if quantidade == 0:
        return None

    return soma_custos / quantidade
        
    
#relatorios
def gerar_resumo_abastecimento(historico):
    
    total_gasto = calcular_total_gasto(historico)
    total_litros = calcular_total_litros(historico)
    quantidade = quantidade_abastecimento(historico)
    media_consumo =calcular_media_consumo_geral(historico)
    media_custo_km = calcular_media_custo_por_km(historico)
    
    return{
        "Total_Gasto": total_gasto,
        "Total_abastecido": total_litros,
        "Quantidade_abastecimento":quantidade,
        "Media_Consumo":media_consumo,
        "Media_Custo_KM": media_custo_km,
        
    }
    
    
def resumo_abastecimento_veiculo(placa):

    historico = historico_abastecimento_veiculo(placa)

    if isinstance(historico, str):
        return historico

    return gerar_resumo_abastecimento(historico)


def listar_abastecimentos():
    abastecimentos = listar_abastecimentos_banco()

    resultado = []

    for abastecimento in abastecimentos:
        resultado.append({
            "id": abastecimento[0],
            "veiculo_id": abastecimento[1],
            "data": abastecimento[2],
            "km": abastecimento[3],
            "combustivel": abastecimento[4],
            "valor_litro": abastecimento[5],
            "quantidade_litro": abastecimento[6],
            "valor_total": abastecimento[7],
            "media_consumo": abastecimento[8],
            "custo_por_km": abastecimento[9]
        })

    return resultado      
      
        