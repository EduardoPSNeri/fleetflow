# FleetFlow para operação local no Windows

## Primeira instalação

1. Extraia todos os arquivos do ZIP para uma pasta gravável, por exemplo, `C:\FleetFlow` se sua conta tiver permissão ou uma pasta em Documentos.
2. Abra `Instalar.bat`. O instalador usa o Python 3.12 x64 existente ou tenta instalá-lo pelo WinGet para o usuário atual. O WinGet precisa de conexão na instalação inicial do Python. Se a janela pedir para reabrir o instalador, execute o mesmo arquivo novamente.
3. Escolha o nome e a senha do administrador. O instalador mostra um asterisco por caractere no terminal do Windows. O banco começa vazio.
4. Ao concluir, o instalador inicia o servidor em segundo plano, abre o FleetFlow em uma janela própria e cria o atalho **FleetFlow** na Área de Trabalho e no menu Iniciar.

A interface já vem compilada e as dependências Python vêm em `wheels`. O cliente usa a conta Windows que fez a instalação. Os outros computadores da rede não acessam essa instalação local.

## Abrir e encerrar

Use o atalho **FleetFlow** ou o arquivo `FleetFlow.exe` na pasta extraída para abrir o sistema. O iniciador reutiliza o servidor local se ele já estiver ativo. Depois de reiniciar o computador, é só abrir o atalho para iniciar o servidor novamente.

A janela usa o modo aplicativo do Microsoft Edge ou do Google Chrome, sem abas nem barra de endereço, com perfil separado em `%LOCALAPPDATA%\FleetFlow\janela`. O servidor permanece ativo quando você fecha a janela. Para encerrá-lo, feche a janela do FleetFlow e execute `Parar.bat`.

Se o servidor falhar ao iniciar, confira `%LOCALAPPDATA%\FleetFlow\servidor.log`. O FleetFlow usa a porta local 8000. Se um programa já estiver usando essa porta, ele deve ser encerrado antes de abrir o FleetFlow.

## Dados e backup

O banco fica em `%LOCALAPPDATA%\FleetFlow\fleetflow.db`, fora da pasta do aplicativo. Reexecutar o instalador preserva a base existente e as contas. Use `Backup.bat` para criar uma cópia consistente, verificada e com nome único em `%LOCALAPPDATA%\FleetFlow\backups`. Guarde uma cópia do backup em armazenamento controlado pela empresa, separado do computador.

Para usar um backup, feche a janela e execute `Parar.bat`. Em seguida, preserve o banco atual em outra pasta e copie a cópia escolhida para a pasta de dados com o nome `fleetflow.db`. Reabra o sistema e valide os cadastros e o acesso antes de voltar a operar.

## Atualização

Faça um backup e feche a janela do FleetFlow. Extraia a versão nova em outra pasta e execute `Instalar.bat` com a mesma conta Windows. O instalador encerra o servidor da versão anterior se ele foi iniciado por este instalador e atualiza os atalhos. Para atualizar a partir da versão que mantém um terminal aberto, encerre a sessão antiga com Ctrl+C antes de instalar.
