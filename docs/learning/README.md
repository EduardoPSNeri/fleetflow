# Projeto Atlas · Guia técnico

## Acompanhe um abastecimento

Comece em `frontend/src/modules.js`. A tela descreve os campos e o método HTTP. Em `frontend/src/main.js`, o formulário serializa os campos numéricos como números e chama `apiRequest`. A função em `frontend/src/api/api.js` envia JSON e adiciona o token Bearer.

`app/routers/abastecimentos.py` recebe e valida o schema. O serviço em `app/services/abastecimento_service.py` abre a transação. O repositório recebe a conexão explicitamente, persiste os registros e deixa o commit a cargo do contexto. Leia `transacao()` em `app/database/database.py` e identifique onde ocorre o rollback quando há uma exceção.

Uma regra extraída do serviço protege o odômetro:

```python
if km < km_atual:
    return "KM de abastecimento inválido"
```

Execute `python -m pytest -q tests/test_api.py`. Depois altere temporariamente o odômetro do abastecimento no teste para prever e comparar as respostas HTTP. Use um banco descartável.

## Acompanhe uma sessão

`app/auth.py` confere a senha com scrypt e cria um token aleatório. A API registra seu hash e a expiração. Em cada chamada, `current_user()` encontra a sessão e `authorize()` avalia método, rota e perfil. O logout deleta a sessão. Veja o teste de revogação e explique o motivo de um token revogado falhar mesmo antes da expiração.

## Acrescente um módulo

Use documentação ou checklist como exemplo. Defina o schema e os campos que devem persistir. Adicione uma tabela com chave estrangeira, implemente as rotas, registre o roteador com a dependência de permissão e ligue os campos na interface. Escreva um teste com captura da resposta, valide o caso de erro e rode a suíte completa.

## Investigação de falhas

Aba Network do navegador mostra método, corpo, resposta e status. Uma resposta 401 indica sessão ausente ou inválida. Uma resposta 403 indica perfil sem permissão. Uma resposta 422 indica que o corpo ou parâmetro não passou na validação. Reproduza com a documentação OpenAPI e consulte o log do servidor. Evite copiar tokens ou dados do motorista para chamados.

## Perguntas para entrevista

- Por que uma verificação de viagem aberta precisa compartilhar a transação com a gravação?
- Como dois abastecimentos simultâneos poderiam afetar o odômetro?
- Qual a diferença entre os hashes usados para senha e para token? Por que um precisa de salt?
- Onde o perfil de visualizador é imposto? Qual teste demonstra isso?
- Como você migraria o uso de `REAL` em valores monetários para centavos inteiros ou `NUMERIC`?
- Quais componentes teriam de mudar para transferir o SQLite para PostgreSQL?
