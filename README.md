# FleetFlow

Gestão de frotas em português do Brasil. Esta versão de demonstração reúne veículos, motoristas, diário de bordo, abastecimentos, manutenção, trocas de óleo, documentação, checklists e custos.

## Instalação operacional no Windows

Baixe o pacote do workflow **Pacote Windows** na aba Actions. Extraia o ZIP e abra `Instalar.bat`. O instalador abre o FleetFlow em uma janela própria e cria atalhos na Área de Trabalho e no menu Iniciar. Você também pode abrir o sistema pelo `FleetFlow.exe` da pasta extraída. Use `Backup.bat` para salvar uma cópia do banco. Consulte o [manual Windows](docs/windows.md).

## Demonstração local

Requisitos: Python 3.12 e Node.js 24. Na raiz do repositório:

```sh
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm ci --prefix frontend
npm run build --prefix frontend
python -m scripts.manage demo fleetflow-demo.db
```

O último comando solicita a senha do usuário **demo**. Use uma senha exclusiva para a demonstração. O arquivo recebe 30 veículos, 20 motoristas e registros sintéticos.

Inicie a aplicação no PowerShell:

```powershell
$env:FLEETFLOW_DB = "fleetflow-demo.db"
$env:FLEETFLOW_DEMO = "1"
python -m uvicorn app.main:app
```

No Linux/macOS:

```sh
FLEETFLOW_DB=fleetflow-demo.db FLEETFLOW_DEMO=1 python -m uvicorn app.main:app
```

Abra [FleetFlow](http://127.0.0.1:8000). Consulte a [API interativa](http://127.0.0.1:8000/docs) e a [saúde do serviço](http://127.0.0.1:8000/health) durante a execução.

## Banco próprio e Docker

Para iniciar uma instalação vazia, selecione um caminho de banco novo com `FLEETFLOW_DB`, deixe `FLEETFLOW_DEMO=0` e crie uma conta com `python -m scripts.manage usuario admin administrador`. Ao usar uma base SQLite anterior, faça uma cópia primeiro. A inicialização cria as tabelas novas e mantém as tabelas existentes.

Com Docker Compose, execute `docker compose up -d --build` e `docker compose exec fleetflow python -m scripts.manage usuario admin administrador`. A aplicação escuta em localhost e persiste o SQLite no volume `data`.

## Desenvolvimento e testes

Execute a API com `python -m uvicorn app.main:app --reload` e o Vite com `npm run dev --prefix frontend`. O proxy do Vite encaminha as rotas ao FastAPI.

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
npm run build --prefix frontend
python -m pytest -q
ruff check --select E9,F63,F7,F82 app scripts tests
pip-audit -r requirements.txt
npm audit --prefix frontend
```

## Documentação

- [Arquitetura, dados e regras de negócio](docs/arquitetura.md)
- [Operação, instalação e administração](docs/operacao.md)
- [Auditoria inicial e roadmap](docs/roadmap.md)
- [Projeto Atlas](docs/learning/README.md)
- [Roteiro de demonstração comercial](docs/demonstracao.md)
- [Changelog](CHANGELOG.md)

[Captura do painel](docs/screenshots/dashboard.png) com a base sintética.

[Design System e experiência FleetFlow 2.0](docs/experiencia-v2.md)
