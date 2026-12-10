# Auditoria inicial e roadmap

| Área | Estado inicial | Mudança desta etapa |
|---|---|---|
| Interface | Vite executava uma chamada para veículos e escrevia no console | Interface navegável e integrada |
| API | Seis módulos operacionais e dashboard | Rotas existentes preservadas, com autenticação obrigatória |
| Segurança | Rotas abertas e ausência de gestão de sessão | Sessões, verificação de perfil, limite de login e auditoria básica |
| Integridade | A validação e as escritas do diário e abastecimento usavam conexões separadas | Transações nesses fluxos e nos cadastros principais |
| Base | SQLite e criação automática das tabelas | Extensão aditiva, backup e base demonstrativa separada |
| Qualidade | Sem suíte versionada nem workflow | Testes de API, teste de navegador e workflow de verificação |

## Próximas entregas

1. PostgreSQL, SQLAlchemy e Alembic, com migração versionada de uma cópia de base existente.
2. Edição completa de veículos e motoristas, centros de custo, vinculação a usuários e separação das permissões de administrador, gestor, operador e motorista.
3. Rotas de documentação para CNH, anexos privados, renovação e notificações. Separar arquivos e dados transacionais.
4. Expansão do diário com origem, destino, finalidade e datas completas. Ordens de serviço, oficina, peças, status e agendamento.
5. Indicadores de utilização, eficiência e custo por quilômetro para períodos comparáveis. Relatórios PDF e Excel. Paginação do lado da API.
6. Testes de carga, política de retenção de dados, restauração em ambiente de homologação, logs estruturados e deploy persistente.

A versão atual é uma candidata à demonstração. Os itens acima fazem parte da maturidade comercial e operacional que ainda precisa ser validada.
