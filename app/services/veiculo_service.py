import json

from app.database.database import transacao
from app.models.veiculo_model import Veiculo
from app.repositories.veiculo_repository import (
    adicionar_veiculo_banco,
    atualizar_km_banco,
    atualizar_status_veiculo_banco,
    buscar_placa_banco,
    buscar_ultimo_numero_frota_banco,
    listar_veiculos_banco,
    substituir_combustiveis_banco,
)

## validações 

def gerar_numero_frota(ultimo_numero_frota):
    if ultimo_numero_frota is None:
        return 1

    return ultimo_numero_frota + 1


def buscar_veiculo(placa):
    veiculo = buscar_placa_banco(placa.upper())

    if not veiculo:
        return "Veículo não encontrado"

    return formatar_veiculo(veiculo)


def formatar_veiculo(veiculo):
    return {
        "id": veiculo[0],
        "numero_frota": veiculo[1],
        "placa": veiculo[2],
        "marca": veiculo[3],
        "modelo": veiculo[4],
        "km": veiculo[5],
        "ativo": bool(veiculo[6]),
        "combustiveis": json.loads(veiculo[7]),
    }


def validar_placa_antiga(placa):

    if len(placa) != 8:
        return False, "Placa inválida"

    if not placa[0:3].isalpha():
        return False, "Placa inválida"

    if placa[3] != "-":
        return False, "Placa inválida"

    if not placa[4:].isdigit():
        return False, "Placa inválida"

    return True, "Placa Válida"


def validar_mercosul(placa):
    
    if len(placa) != 7:
        return False, "Placa Mercosul invalida"
    
    if not placa[0:3].isalpha():
        return False, "Placa Mercosul invalida"
    
    if not placa[3].isdigit():
        return False, "Placa Mercosul invalida"

    if not placa[4].isalpha():
        return False, "Placa Mercosul invalida"

    if not placa[5:7].isdigit():
        return False, "Placa Mercosul invalida"
    
    return True, "Placa Mercosul valida"


def validar_km(km):
    if km < 0:
        return False, "KM invalido"
    return True, "KM Válido"

## açoes - cadastro, atualizaçoes

def cadastrar_veiculo(placa, marca, modelo, km, combustiveis):
    
    with transacao() as conexao:
        placa = placa.strip().upper()
    
        #1 - Validações dos dados recebidos
        placa_valida_antiga, mensagem_antiga = validar_placa_antiga(placa)
        placa_mercosul_valida, mensagem_mercosul = validar_mercosul(placa)
    
        if not (placa_valida_antiga or placa_mercosul_valida):
            return (mensagem_antiga or mensagem_mercosul)
    
        km_valido, mensagem = validar_km(km)
    
        if not km_valido:
            return mensagem
    

        veiculo_existente = buscar_placa_banco(placa, conexao=conexao)

        if veiculo_existente is not None:
            return "Veículo já cadastrado"
    

        ultimo_numero_frota = buscar_ultimo_numero_frota_banco(conexao=conexao)
        proximo_numero = gerar_numero_frota(ultimo_numero_frota)

    
        novo_veiculo = Veiculo(proximo_numero, placa, marca, modelo, km, combustiveis)
    
        resultado = adicionar_veiculo_banco(
            novo_veiculo.numero_frota,
            novo_veiculo.placa,
            novo_veiculo.marca,
            novo_veiculo.modelo,
            novo_veiculo.km,
            novo_veiculo.ativo,
            conexao=conexao
    )
        
        if not resultado:
            return "Erro de integridade ao cadastrar veículo"
    
        if combustiveis:
            veiculo_id = buscar_placa_banco(placa, conexao=conexao)[0]
            substituir_combustiveis_banco(conexao, veiculo_id, combustiveis)
        return "Veículo cadastrado com sucesso"


def inativar_veiculo(placa):
    veiculo_encontrado = buscar_placa_banco(placa)

    if not veiculo_encontrado:
        return "Veículo não encontrado"

    ativo = veiculo_encontrado[6]

    if not ativo:
        return "O veículo já está inativo."

    atualizar_status_veiculo_banco(placa, False)

    return "Veículo inativado com sucesso"


def ativar_veiculo(placa):
    veiculo_encontrado = buscar_placa_banco(placa)

    if not veiculo_encontrado:
        return "Veículo não encontrado"

    ativo = veiculo_encontrado[6]

    if ativo:
        return "O veículo já está ativo."

    atualizar_status_veiculo_banco(placa, True)

    return "Veículo ativado com sucesso" 
    
    
def atualizar_km_veiculo(placa, novo_km):
    with transacao() as conexao:
        veiculo = buscar_placa_banco(placa, conexao=conexao)
        if not veiculo:
            return "Veículo não encontrado"
        if novo_km <= veiculo[5]:
            return "KM inválido"
        atualizar_km_banco(placa, novo_km, conexao=conexao)
        return "KM atualizado com sucesso"


def listar_veiculos():
    return [formatar_veiculo(veiculo) for veiculo in listar_veiculos_banco()]
