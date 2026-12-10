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
2. Edição completa de veículos e motoristas, centros de custo, vinculação de conta a condutor e administração completa do ciclo de vida de contas.
3. Rotas de documentação para CNH, anexos privados, renovação e notificações. Separar arquivos e dados transacionais.
4. Expansão do diário com origem, destino, finalidade e datas completas. Ordens de serviço, oficina, peças, status e agendamento.
5. Indicadores de utilização, eficiência e custo por quilômetro para períodos comparáveis. Relatórios PDF e Excel. Paginação do lado da API.
6. Testes de carga, política de retenção de dados, restauração em ambiente de homologação, logs estruturados e deploy persistente.

A versão atual é uma candidata à demonstração. Os itens acima fazem parte da maturidade comercial e operacional que ainda precisa ser validada.

## Revisão de prontidão comercial

| Área | Revisão entregue | Condição para a próxima etapa |
|---|---|---|
| Apresentação, login e navegação | Teste da apresentação, troca de tema, busca global, menu móvel e perfis de acesso. A interface trata falha de rede e resposta inesperada da API. | Recuperação de senha e homologação em dispositivos de clientes. |
| Painel e notificações | Indicadores calculados sobre a mesma leitura do SQLite, evolução mensal agregada e despesas recentes limitadas na API. | Medir tempo de resposta com bases das dimensões esperadas em produção. |
| Veículos e motoristas | Fichas com histórico por cadastro. O odômetro usa atualizações transacionais e o abastecimento respeita os combustíveis cadastrados. | Vincular contas de motorista aos respectivos condutores. |
| Diário e abastecimento | Validação de datas, horas e resultados numéricos. O diário tem filtro por veículo e condutor. | Modelar data e hora completas para viagens de mais de um dia e definir a regra de consumo para abastecimentos parciais. |
| Manutenção e troca de óleo | Históricos por veículo e alertas consultados no mesmo snapshot do painel. | Definir planos por componente, oficina e eventos de revisão. |
| Documentação e checklists | Histórico filtrado por veículo e inspeções de exemplo na demonstração. | Acrescentar renovação, anexos e fluxo de tratamento de irregularidades. |
| Custos e relatórios | Painel e relatório compartilham a origem de despesas. Exportação CSV validada no navegador. | Paginação na API e revisão da precisão monetária para integrações contábeis. |
| Administração | Inativação e reativação com revogação de sessões. A migração mantém contas existentes ativas. | Recuperação de senha, eventos de auditoria com entidade afetada e política de retenção. |
| Instalação e operação | Migração aditiva, testes de preservação de contas e backup, e configuração para serviço único com armazenamento persistente. | Homologar instalação Windows, carga concorrente, restauração de uma base representativa, monitoramento e política de acesso e retenção de dados pessoais. |

A instalação continua voltada a uma única operação por base SQLite. Para oferecer SaaS compartilhado, é necessário definir e testar o isolamento entre empresas. Antes de abrir acesso comercial, homologue o ambiente de produção e os fluxos com o primeiro cliente.
