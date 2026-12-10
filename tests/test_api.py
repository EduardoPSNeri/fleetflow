from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app import auth
from app.database import database
from app.main import app

PASSWORD = "senha-exclusiva-testes"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "CAMINHO_BANCO", tmp_path / "test.db")
    with TestClient(app) as test_client:
        auth.create_user("gestor", PASSWORD, "gestor")
        auth.create_user("leitura", PASSWORD, "visualizador")
        yield test_client


def login(client, username="gestor"):
    response = client.post("/auth/login", json={"login": username, "senha": PASSWORD})
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["token"]}


def test_access_and_revocation(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/veiculos/").status_code == 401
    viewer = login(client, "leitura")
    assert client.get("/dashboard/", headers=viewer).status_code == 200
    assert client.get("/motoristas/", headers=viewer).status_code == 403
    assert client.post("/veiculos/", headers=viewer, json={}).status_code == 403
    assert client.delete("/auth/session", headers=viewer).status_code == 204
    assert client.get("/veiculos/", headers=viewer).status_code == 401


def test_login_limit(client):
    for _ in range(10):
        assert client.post("/auth/login", json={"login": "gestor", "senha": "inválida"}).status_code == 401
    assert client.post("/auth/login", json={"login": "gestor", "senha": PASSWORD}).status_code == 429


def test_operations(client):
    headers = login(client)
    vehicle = {"placa": "TST1A23", "marca": "Fiat", "modelo": "Strada", "km": 10000,
               "combustiveis": ["Gasolina"]}
    driver = {"nome": "Condutor Teste", "cpf": "00000000001", "cnh": "00000000001", "categoria_cnh": "B"}
    assert client.post("/veiculos/", headers=headers, json=vehicle).status_code == 201
    assert client.post("/motoristas/", headers=headers, json=driver).status_code == 201
    trip = {"placa": vehicle["placa"], "cpf": driver["cpf"], "data": "2026-01-01",
            "hora_saida": "09:00", "km_saida": 10000}
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(client.post, "/diario-bordo/saida", headers=headers, json=trip)
                   for _ in range(2)]
        assert sorted(f.result().status_code for f in futures) == [201, 400]
    finish = {"placa": vehicle["placa"], "hora_chegada": "10:00", "km_chegada": 10100}
    assert client.patch("/diario-bordo/chegada", headers=headers, json=finish).status_code == 200
    fueling = {"placa": vehicle["placa"], "data": "2026-01-01", "km": 10099,
               "combustivel": "Gasolina", "valor_litro": 5.5, "quantidade_litro": 20}
    assert client.post("/abastecimentos/", headers=headers, json=fueling).status_code == 400
    fueling["km"] = 10100
    assert client.post("/abastecimentos/", headers=headers, json=fueling).status_code == 201
    assert client.get("/dashboard/", headers=headers).json()["custo_total_frota"] == 110

    document = {"placa": vehicle["placa"], "tipo": "Seguro", "referencia": "Apólice teste",
                "vencimento": "2026-01-05"}
    assert client.post("/documentos/", headers=headers, json=document).status_code == 201
    assert client.get("/documentos/", headers=headers).json()[0]["referencia"] == "Apólice teste"
    inspection = {"placa": vehicle["placa"], "data": "2026-01-01", "etapa": "Antes da viagem",
                  **dict.fromkeys(["pneus", "freios", "iluminacao", "oleo", "equipamentos"], "Regular")}
    assert client.post("/checklists/", headers=headers, json=inspection).status_code == 201
    assert len(client.get("/checklists/", headers=headers).json()) == 1
    filtered = client.get("/custos/?inicio=2026-01-01&fim=2026-01-01", headers=headers).json()
    assert filtered == [{"placa": "TST1A23", "data": "2026-01-01", "categoria": "Combustível", "valor": 110}]
    assert client.get("/custos/?inicio=2026-01-02", headers=headers).json() == []


def test_admin_permissions_and_audit(client):
    auth.create_user("admin", PASSWORD, "administrador")
    admin = login(client, "admin")
    manager = login(client)
    assert client.get("/administracao/usuarios", headers=manager).status_code == 403
    operator = {"login": "operador", "senha": PASSWORD, "perfil": "operador"}
    assert client.post("/administracao/usuarios", headers=admin, json=operator).status_code == 201
    assert client.post("/administracao/usuarios", headers=admin, json=operator).status_code == 409
    assert all("senha" not in user for user in client.get("/administracao/usuarios", headers=admin).json())
    assert client.patch("/veiculos/TST1A23/inativar", headers=login(client, "operador")).status_code == 403
    audit = client.get("/administracao/auditoria", headers=admin).json()
    assert any(row["rota"] == "/administracao/usuarios" and row["status"] == 201 for row in audit)
