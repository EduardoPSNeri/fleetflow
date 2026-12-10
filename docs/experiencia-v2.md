# FleetFlow 2.0 · Fleet Intelligence

## Direção visual

Indigo organiza as ações centrais e as projeções financeiras. Lime destaca a marca e a ação principal, Midnight concentra a navegação e Cyan separa séries de despesas. Amber indica atenção. A navegação contextual de Linear e Notion, a hierarquia de relatórios de Stripe e Ramp, a separação operacional de Samsara e Geotab e a consistência tipográfica de Geist deram as referências iniciais.

- [Linear Triage](https://linear.app/docs/triage) e [Notion Sidebar](https://www.notion.com/help/navigate-with-the-sidebar)
- [Stripe Dashboard](https://support.stripe.com/topics/dashboard) e [Ramp Reporting](https://support.ramp.com/real-time-reporting/)
- [Samsara Fleets](https://www.samsara.com/pdf/docs/samsara-for-fleets.pdf) e [Geotab](https://www.geotab.com/)
- [Vercel Geist](https://vercel.com/geist/introduction)

## Marca e componentes

Use [o símbolo](../frontend/public/favicon.svg) em espaços quadrados e nos atalhos. Use [a assinatura para fundo claro](../frontend/public/fleetflow-claro.svg) ou [a assinatura para fundo escuro](../frontend/public/fleetflow-escuro.svg) com uma margem de pelo menos um quarto da largura do símbolo.

| Grupo | Padrão |
|---|---|
| Tokens | Superfície, texto, contraste, estados semânticos, raio, espaçamento fluido e elevação em `styles/global.css`. A escala tipográfica usa tamanho responsivo nos títulos e fonte de sistema local. |
| Navegação | Sidebar agrupada, modo recolhido, drawer nativo no celular, breadcrumb e paleta de comandos. |
| Controles | `control` combina ícone Lucide e rótulo. Controles só com ícone usam nome acessível e tooltip nativo. `button` atende ações de texto. |
| Feedback | `feedback` anuncia estado e erro, skeleton sinaliza carregamento e badges mantêm o nome do estado visível. O CSS respeita preferência de movimento reduzido. |
| Tabelas | Busca, ordenação, filtros por situação quando aplicáveis, paginação e alternativa em cartões semânticos no celular. |
| Modal | `dialog.showModal` gerencia foco e Escape. Use confirmação antes de mudar a situação de um cadastro. |
| Visualização | Barras com legendas, descrição em foco e hover, estado vazio e ranking. O componente financeiro usa os valores da API. |

## Antes e depois

[Dashboard anterior](screenshots/dashboard.png) · [Dashboard atual com dados demonstrativos](../frontend/public/demo-dashboard.jpg).

A versão anterior mostrava quatro totais e um ranking. A nova separa atividade, vencimentos e finanças, abre registro de viagem diretamente do painel e exibe o histórico ao selecionar a placa. A navegação no celular usa drawer e as listas operacionais apresentam os campos de cada linha em cartões. Cadastros de veículos e motoristas têm edição de identificação sem mudar as chaves usadas pelo histórico.

## Indicadores e contratos

- Disponível significa ativo e sem viagem aberta. Viagem aberta é saída sem retorno no diário, independente da situação cadastral atual. O painel não tem dados de localização.
- Alertas somam itens vencidos e próximos de vencimento ou quilometragem. A mesma fonte alimenta a central e os contadores.
- A evolução agrupa despesas pelo mês da data registrada. O filtro do painel aplica-se ao gráfico e ao seu total. O ranking mantém o período histórico e os eventos recentes seguem os registros da API.
- A comparação percentual usa os dois meses de calendário anteriores completos e exige lançamentos nos dois meses e um total anterior positivo.
- A página financeira consulta a API com datas, placa e categoria. O CSV inclui todos os resultados do filtro, e a tabela mostra os doze mais recentes.
- `PATCH /veiculos/{placa}/cadastro` edita marca, modelo e combustíveis permitidos. `PATCH /motoristas/{cpf}/cadastro` edita nome, CNH e categoria. As duas operações reaproveitam autorização, transações e auditoria. Motoristas seguem acessíveis somente aos perfis operacionais autorizados.

## Validação e limites

Os testes de navegador cobrem autenticação, troca de tema, navegação, comando por teclado, edição, visibilidade por perfil, exportação e o painel nas larguras 360, 390, 768, 1024, 1366, 1440 e 1920 px. A avaliação de acessibilidade inclui estados sem depender apenas de cor, foco visível, rótulos, diálogos nativos, movimento reduzido e busca por teclado. A conformidade WCAG 2.2 AA integral depende de auditoria com tecnologias assistivas.

A edição atual mantém placa, CPF, odômetro e histórico pelos fluxos originais. Agendamento, vínculos do motorista, atualização de documentos, filtros globais de listas, permissões granulares, alertas por canal, comparação financeira arbitrária, eficiência por km e personalização de colunas permanecem como necessidades de produto. O painel recebe valores agregados. As fichas consultam apenas o histórico do cadastro selecionado. As listagens gerais ainda retornam todos os registros.

## Instalação e apresentação

No ambiente de trabalho, execute `npm ci --prefix frontend` seguido de `npm run build --prefix frontend`. A API passa a servir o painel e `/apresentacao.html`. No Windows, use o ZIP do workflow **Pacote Windows** e o [manual de instalação](windows.md).

Em uma demonstração, abra a apresentação, entre com a base demonstrativa, mostre o gráfico de custos e os avisos, use Ctrl+K para abrir Veículos, consulte o histórico de uma placa e finalize filtrando e exportando despesas.
