import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright

PASSWORD = "senha-exclusiva-testes"


def test_demo_workflow(tmp_path, monkeypatch):
    from socket import socket

    from app import auth
    from app.database import database
    from scripts import manage

    root = Path(__file__).resolve().parents[1]
    assert (root / "frontend/dist/index.html").exists(), "Execute npm run build --prefix frontend."
    db = tmp_path / "demo.db"
    monkeypatch.setattr(manage, "getpass", lambda _: PASSWORD)
    manage.seed(db)
    monkeypatch.setattr(database, "CAMINHO_BANCO", db)
    auth.create_user("leitura", PASSWORD, "visualizador")
    auth.create_user("admin", PASSWORD, "administrador")
    with socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
        cwd=root, env={**os.environ, "FLEETFLOW_DB": str(db), "FLEETFLOW_DEMO": "1"},
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(50):
            try:
                with urlopen(base + "/health", timeout=0.5):
                    break
            except URLError:
                if server.poll() is not None:
                    raise
                time.sleep(0.1)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
            page = browser.new_page(viewport={"width": 1440, "height": 920}, accept_downloads=True, reduced_motion="reduce")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            def capture(name):
                directory = os.getenv("FLEETFLOW_SCREENSHOTS")
                if directory:
                    page.screenshot(path=Path(directory) / (name + ".jpg"), quality=85, full_page=True)

            def viewport_has_no_page_overflow():
                return page.evaluate("document.documentElement.scrollWidth === window.innerWidth")

            page.goto(base + "/apresentacao.html")
            expect(page.get_by_role("heading", name="Controle a frota em cada etapa da operação.")).to_be_visible()
            if (root / "frontend/public/demo-dashboard.jpg").exists():
                expect(page.locator(".marketing-hero img")).to_have_js_property("complete", True)
                assert page.locator(".marketing-hero img").evaluate("image => image.naturalWidth") > 0
                capture("apresentacao")
            page.goto(base)
            capture("login")
            page.get_by_label("Usuário").fill("demo")
            page.get_by_label("Senha", exact=True).fill(PASSWORD)
            page.get_by_role("button", name="Entrar").click()
            expect(page.get_by_text("Central de alertas")).to_be_visible()
            expect(page.get_by_text("Veículos cadastrados")).to_be_visible()
            expect(page.get_by_text("Ambiente demonstrativo", exact=True).filter(visible=True)).to_be_visible()
            capture("dashboard")
            for width in (360, 390, 768, 1024, 1366, 1440, 1920):
                page.set_viewport_size({"width": width, "height": 920})
                expect(page.get_by_text("Ambiente demonstrativo", exact=True).filter(visible=True)).to_be_visible()
                assert viewport_has_no_page_overflow(), f"Dashboard excedeu a largura de {width}px"
                if width == 390:
                    capture("mobile")
            page.set_viewport_size({"width": 1440, "height": 920})
            page.get_by_role("button", name="Tema").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark")
            capture("tema-escuro")
            page.get_by_role("button", name="Tema").click()
            page.keyboard.press("Control+k")
            page.get_by_role("searchbox", name="Buscar módulo ou ação").fill("veiculos")
            page.get_by_role("dialog").get_by_role("button", name="Veículos", exact=True).click()
            expect(page.get_by_role("cell", name="DEM0030")).to_be_visible()
            capture("veiculos")
            page.get_by_role("button", name="DEM0030", exact=True).click()
            expect(page.get_by_role("button", name="Voltar para veículos")).to_be_visible()
            page.get_by_role("button", name="Documentos", exact=True).click()
            expect(page.locator(".timeline")).to_be_visible()
            capture("detalhes-veiculo")
            page.get_by_role("button", name="Editar cadastro").click()
            page.get_by_label("Modelo").fill("Versão revisada")
            page.get_by_role("button", name="Salvar").click()
            expect(page.get_by_role("heading", name="Versão revisada", exact=False)).to_be_visible()
            page.get_by_role("button", name="Voltar para veículos").click()

            page.get_by_role("button", name="Cadastrar veículo").click()
            page.get_by_label("Placa").fill("TST1A23")
            page.get_by_label("Marca").fill("Fiat")
            page.get_by_label("Modelo").fill("Toro")
            page.get_by_label("Quilometragem").fill("1000")
            page.get_by_role("checkbox", name="Gasolina").check()
            page.get_by_role("checkbox", name="Etanol").check()
            page.get_by_role("button", name="Salvar").click()
            expect(page.get_by_text("Registro salvo com sucesso.")).to_be_visible()
            page.get_by_role("searchbox").fill("TST1A23")
            expect(page.get_by_role("cell", name="TST1A23")).to_be_visible()

            for label, filename in (
                ("Motoristas", "motoristas"), ("Diário de bordo", "diario-bordo"),
                ("Abastecimentos", "abastecimentos"), ("Manutenções", "manutencoes"),
                ("Trocas de óleo", "trocas-oleo"), ("Documentação", "documentos"),
                ("Checklists", "checklists"),
            ):
                page.get_by_role("button", name=label, exact=True).click()
                expect(page.locator(".list-panel table")).to_be_visible()
                capture(filename)

            page.get_by_role("button", name="Custos e relatórios").click()
            expect(page.get_by_text("Total no período", exact=False)).to_be_visible()
            capture("custos")
            with page.expect_download() as download:
                page.get_by_role("button", name="Exportar CSV").click()
            assert download.value.suggested_filename == "fleetflow-custos.csv"
            assert "Combustível" in Path(download.value.path()).read_text(encoding="utf-8-sig")

            page.get_by_role("button", name="Sair").click()
            expect(page.get_by_role("button", name="Entrar")).to_be_visible()
            page.set_viewport_size({"width": 390, "height": 844})
            page.get_by_label("Usuário").fill("leitura")
            page.get_by_label("Senha", exact=True).fill(PASSWORD)
            page.get_by_role("button", name="Entrar").click()
            expect(page.get_by_text("Central de alertas")).to_be_visible()
            expect(page.get_by_role("button", name="Motoristas", exact=True)).to_have_count(0)
            page.get_by_role("button", name="Menu").click()
            expect(page.get_by_role("navigation")).to_be_visible()
            expect(page.get_by_role("navigation").get_by_role("button", name="Motoristas", exact=True)).to_have_count(0)
            page.get_by_role("button", name="Fechar menu").click()
            expect(page.get_by_role("navigation")).to_be_hidden()
            page.get_by_role("button", name="Sair").click()
            page.set_viewport_size({"width": 1440, "height": 920})
            page.get_by_label("Usuário").fill("admin")
            page.get_by_label("Senha", exact=True).fill(PASSWORD)
            page.get_by_role("button", name="Entrar").click()
            page.get_by_role("button", name="Administração").click()
            page.get_by_label("Usuário").fill("novo")
            page.get_by_label("Senha inicial").fill(PASSWORD)
            page.get_by_label("Perfil").select_option("operador")
            page.get_by_role("button", name="Criar conta").click()
            expect(page.get_by_role("cell", name="novo")).to_be_visible()
            row = page.get_by_role("row").filter(has=page.get_by_role("cell", name="novo", exact=True))
            page.once("dialog", lambda dialog: dialog.accept())
            row.get_by_role("button", name="Inativar").click()
            expect(row.get_by_role("button", name="Reativar")).to_be_visible()
            row.get_by_role("button", name="Reativar").click()
            expect(row.get_by_role("button", name="Inativar")).to_be_visible()
            page.get_by_role("button", name="Auditoria").click()
            expect(page.get_by_role("cell", name="/administracao/usuarios", exact=True)).to_be_visible()
            expect(page.get_by_role("cell", name="/administracao/usuarios/{usuario_id}/status", exact=True)).to_have_count(2)
            assert errors == []
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=10)
