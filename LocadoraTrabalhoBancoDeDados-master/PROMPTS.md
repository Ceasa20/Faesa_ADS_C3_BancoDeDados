# Registro de prompts

Este arquivo resume os prompts usados no desenvolvimento, as ferramentas
consultadas e como o grupo aproveitou as respostas. Os textos não são
transcrições literais.

## 1. Revisar esquema e scripts Oracle

- **Prompt utilizado (resumido):** Revise as consultas de locação, os nomes de
  tabelas e colunas, os dados de exemplo e os scripts de banco.
- **Fonte:** Copilot no VS Code.
- **O que o grupo fez com a resposta:** Alinhou os dados à coluna
  `DIAS_LOCACAO`, ajustou caminhos dos scripts e melhorou o tratamento de erros
  e comandos SQL vazios.

## 2. Revisar operações e regras da locadora

- **Prompt utilizado (resumido):** Revise as operações de locação, os
  relatórios e as regras de cadastro, validação, finalização e exclusão.
- **Fonte:** Copilot no VS Code.
- **O que o grupo fez com a resposta:** Ajustou controllers e relatórios,
  adicionou validações e status ativo/inativo para carros e clientes e
  confirmou os fluxos de finalização e exclusão.

## 3. Revisar execução e manutenção

- **Prompt utilizado (resumido):** Analise o projeto e a execução na VM Linux,
  apontando problemas confirmados e itens que dependem da configuração.
- **Fonte:** Copilot no VS Code.
- **O que o grupo fez com a resposta:** Verificou consultas, integridade,
  conexão e inicialização, registrou pontos de atenção e adicionou regras para
  ignorar arquivos de cache Python no Git.

## 4. Adaptar a aplicação para MongoDB

- **Prompt utilizado (resumido):** Adapte as operações e os relatórios para
  MongoDB e prepare a migração dos dados existentes do Oracle.
- **Fonte:** Claude Code e Copilot no VS Code.
- **O que o grupo fez com a resposta:** Adaptou a aplicação para usar MongoDB
  após a migração e manteve o Oracle como origem dos dados.

## 5. Corrigir autenticação do MongoDB

- **Prompt utilizado (resumido):** Analise por que o MongoDB não estava
  autenticando e indique o ajuste necessário na URI de conexão.
- **Fonte:** Chat GPT.
- **O que o grupo fez com a resposta:** Alterou a URI em
  `src/conexion/mongo_queries.py` para especificar o banco de autenticação:
  `f"@{self.host}:{self.port}/?authSource=admin"`.
