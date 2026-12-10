# FleetFlow para operação local no Windows

## Primeira instalação

1. Extraia todos os arquivos do ZIP para uma pasta gravável, por exemplo, `C:\FleetFlow` se sua conta tiver permissão ou uma pasta em Documentos.
2. Abra `Instalar.bat`. O instalador usa o Python 3.12 x64 existente ou tenta instalá-lo pelo WinGet para o usuário atual. O WinGet precisa de conexão na instalação inicial do Python. Se a janela pedir para reabrir o instalador, execute o mesmo arquivo novamente.
3. Escolha o nome e a senha do administrador. O instalador mostra um asterisco por caractere no terminal do Windows. O banco começa vazio.
4. Abra `Iniciar.bat`. O FleetFlow abre no navegador em `http://127.0.0.1:8000/`. Mantenha a janela aberta enquanto estiver usando o sistema. Para encerrar, pressione Ctrl+C nessa janela.

A interface já vem compilada e as dependências Python vêm em `wheels`. O cliente usa a conta Windows que fez a instalação. Os outros computadores da rede não acessam essa instalação local.

## Dados e backup

O banco fica em `%LOCALAPPDATA%\FleetFlow\fleetflow.db`, fora da pasta do aplicativo. Reexecutar o instalador preserva a base existente e as contas. Use `Backup.bat` para criar uma cópia consistente, verificada e com nome único em `%LOCALAPPDATA%\FleetFlow\backups`. Guarde uma cópia do backup em armazenamento controlado pela empresa, separado do computador.

Para usar um backup, encerre o FleetFlow, preserve o banco atual em outra pasta e copie a cópia escolhida para a pasta de dados com o nome `fleetflow.db`. Reabra o sistema e valide os cadastros e o acesso antes de voltar a operar.

## Atualização

Faça um backup, encerre o FleetFlow, extraia a versão nova em outra pasta e execute `Instalar.bat` ali com a mesma conta Windows. Em seguida, use o `Iniciar.bat` da versão nova. Se o servidor disser que a porta 8000 está ocupada, feche a instância anterior ou identifique o aplicativo que está usando a porta.
