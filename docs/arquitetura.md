# Arquitetura e regras de negócio

```mermaid
flowchart TD
  UI["Interface Vite"] --> API["Rotas FastAPI"]
  API --> Auth["Autenticação e permissões"]
  API --> S["Serviços da frota"]
  S --> R["Repositórios"]
  Auth --> DB["SQLite"]
  R --> DB
  API --> M["Consultas de custos e inspeções"]
  M --> DB
```

A API recebe JSON. Schemas Pydantic validam dados de entrada e os serviços aplicam as regras de negócio. Repositórios cuidam do SQL parametrizado. Veículos e motoristas preservam as rotas legadas. Inspeções e custos concentram suas consultas em módulos próprios. A documentação OpenAPI fica em `/docs`.

```mermaid
erDiagram
  VEICULOS ||--o{ VEICULO_COMBUSTIVEIS : permite
  VEICULOS ||--o{ ABASTECIMENTOS : registra
  VEICULOS ||--o{ DIARIO_BORDO : realiza
  MOTORISTAS ||--o{ DIARIO_BORDO : conduz
  VEICULOS ||--o{ MANUTENCOES : recebe
  VEICULOS ||--o{ TROCAS_OLEO : recebe
  VEICULOS ||--o{ DOCUMENTOS : possui
  VEICULOS ||--o{ CHECKLISTS : possui
  USUARIOS ||--o{ SESSOES : inicia
  USUARIOS ||--o{ AUDITORIA : origina
```

- A placa é única e o número de frota é atribuído no cadastro.
- Um veículo e um motorista ativos podem participar de uma viagem aberta por vez. A saída exige odômetro igual ou superior ao do cadastro. O retorno precisa respeitar as quilometragens da saída e do cadastro.
- Abastecimento valida combustível, preço, quantidade e odômetro. Quando o veículo tem combustíveis permitidos cadastrados, o abastecimento deve usar uma dessas opções. O cálculo depende do intervalo entre dois registros, de modo que o primeiro abastecimento inicia o histórico.
- As gravações de saída, retorno e abastecimento usam `BEGIN IMMEDIATE` para serializar verificações e mudanças do odômetro. SQLite mantém as chaves estrangeiras habilitadas por conexão.
- Documentos mostram situações vencida, próxima em até 30 dias e vigente. Checklists registram cinco condições e observações antes ou depois do uso.
- Custos somam abastecimentos, manutenção e trocas de óleo. A visão SQLite `custos_operacionais` reúne as três fontes para o painel e o relatório. O painel calcula os indicadores em uma transação de leitura e entrega a evolução mensal agregada, os alertas e cinco despesas recentes em uma requisição. O relatório filtra as linhas por período, veículo e categoria.

## Decisões arquiteturais

### ADR 001 · Manter o monólito e o SQLite nesta etapa

A base existente tinha seis tabelas operacionais e repositórios SQL nativos. Manter o esquema reduz o risco de migração para quem já possui dados. A contrapartida é a serialização de escritas e a necessidade de volume persistente em deploy. A migração para PostgreSQL exige testes de compatibilidade e revisão de tipos, agregações e concorrência.

### ADR 002 · Servir a interface junto da API

O FastAPI serve o build Vite, e o ambiente de desenvolvimento usa o proxy do Vite. Isso permite chamadas de mesma origem e deploy de um único serviço. O código da interface usa DOM nativo e escreve valores de usuário com `textContent`. A sessão fica em memória e é perdida ao recarregar a página, embora o token continue válido até revogação ou expiração.

### ADR 003 · Sessões opacas revogáveis

O banco guarda o SHA-256 do token aleatório, vinculado à conta e à expiração de oito horas. A senha usa scrypt com salt por usuário. A dependência do FastAPI confere as permissões a cada requisição. O auditor armazena o identificador interno, o molde da rota, o método, o horário e o status das mutações autenticadas.
