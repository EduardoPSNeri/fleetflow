# Operação e administração

## Uso diário

Em **Veículos** e **Motoristas**, cadastre os registros e mantenha os estados ativos atualizados. Em **Diário de bordo**, registre saída com condutor e odômetro e encerre no retorno. Em **Abastecimentos**, registre os litros e o preço unitário. O formulário oferece os combustíveis permitidos no cadastro do veículo. Veículos com a lista em branco aceitam os combustíveis disponíveis no sistema. Use **Manutenções** e **Trocas de óleo** para registrar custos e prazos por odômetro. Use **Documentação** para vencimentos e **Checklists** para inspeções. A página **Custos e relatórios** permite filtrar despesas e exportar CSV.

## Contas e permissões

Crie contas no servidor com `python -m scripts.manage usuario LOGIN PERFIL`. A senha é solicitada de modo interativo.

| Perfil | Acesso efetivo nas rotas de negócio |
|---|---|
| Administrador | Consulta, gravação, cadastro, inativação e reativação de contas, além de leitura de auditoria |
| Gestor | Consulta e gravação |
| Operador | Consulta e gravação operacional, com ativação e inativação reservadas à gestão |
| Visualizador | Consulta, com exclusão das rotas de cadastro de motoristas que retornam CPF e CNH |
| Motorista | Somente autenticação e sessão. As permissões vinculadas a um condutor estão pendentes |

Na tela Administração, a inativação encerra todas as sessões da conta. A reativação exige um novo login. O administrador conectado só pode alterar a situação de outras contas.

Use TLS ao expor a instalação a outros dispositivos. O limite de login considera o endereço remoto observado pelo servidor. Em instalações com proxy, configure a confiança nesse proxy para que o limite represente o endereço do cliente. Limite acesso ao arquivo SQLite e aos backups. Defina com a empresa prazos de retenção e pessoas autorizadas a tratar dados pessoais.

## Backup e restauração

Com `FLEETFLOW_DB` apontando para o banco da instalação, rode `python -m scripts.manage backup copia-2026-12-10.db`. O comando usa o backup consistente do SQLite, verifica a integridade e publica somente em um caminho novo.

Para restaurar, pare a aplicação, preserve o arquivo em uso, configure `FLEETFLOW_DB` para uma cópia da restauração com permissão de escrita e reinicie. Confira `/health`, o login e os registros antes de redirecionar os usuários. O backup inclui sessões, portanto restaure em ambiente isolado e revogue sessões antigas antes de abrir o acesso.

Para reiniciar uma demonstração, rode o comando `demo` com um nome diferente, aponte `FLEETFLOW_DB` para o arquivo novo e reinicie com `FLEETFLOW_DEMO=1`.
