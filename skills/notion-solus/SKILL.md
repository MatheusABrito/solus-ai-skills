---
name: notion-solus
description: Sincroniza análises de demandas, diagnósticos técnicos e evidências de testes do Antigravity diretamente para a base central de Chamados Solus no Notion do usuário. Use sempre que o usuário pedir para enviar, salvar, registrar ou sincronizar um artefato ou chamado no Notion.
---

# Sincronização de Chamados com Notion - Solus Saúde

Esta skill gerencia a publicação e atualização contínua de análises de demandas e evidências de testes no banco de dados central do Notion do usuário.

## Configuração
* **Script de Execução:** `%USERPROFILE%\.gemini\config\scripts\notion_sync.py`
* **Credenciais:** Armazenadas em `%USERPROFILE%\.gemini\config\notion_config.json`

## Como Usar

Para sincronizar qualquer artefato Markdown gerado na sessão com o Notion, execute:

```bash
python "%USERPROFILE%\.gemini\config\scripts\notion_sync.py" "<caminho_do_arquivo_md>" <numero_chamado> "<titulo_do_chamado>" "<modulo>" "<status>" "<tipo>" "<branch>"
```

### Parâmetros:
1. `caminho_do_arquivo_md`: Caminho absoluto do artifact (ex: `<appDataDir>\brain\<conversation-id>/analise_demanda_566813.md`).
2. `numero_chamado`: Apenas os dígitos do chamado (ex: `566813`).
3. `titulo_do_chamado`: Título conciso da demanda.
4. `modulo`: `Estrutural`, `SolusWeb`, `Contas`, `Comercial` ou `Outro`.
5. `status`: `Implementado e Validado`, `Aprovado para Dev`, `Em Análise` ou `Bloqueado`.
6. `tipo`: `Bug` ou `Evolução`.
7. `branch`: Nome da branch Git associada (ex: `hotfix/(566813)...`).

O script converte blocos de Markdown para blocos nativos do Notion (Headings, Code, Callouts, Tabelas, Listas) e retorna a URL direta da página criada.
