---
name: review-db-solus
description: 'Revisão de código PL/SQL e scripts de banco Oracle no padrão corporativo Solus Saúde. Verifica DDL via PKG_DDL, limite de 30 caracteres, SQL injection em SQL dinâmico, sintaxe ANSI proibida, SELECT INTO sem tratamento, commits indevidos, encoding ANSI/Windows-1252 e performance. Suporta PRs mistos com aplicação (PHP/Delphi/Java).'
when_to_use: 'Use ao revisar diff, PR, pull request, branch ou scripts SQL (.sql) de banco de dados Oracle da Solus Saúde ("revisa esse script sql", "code review plsql", "revisa o banco", "pode rodar no solus update?"). Se o PR contiver arquivos de aplicação (.php, .pas, .java), esta skill também analisa os impactos na camada de aplicação de forma integrada.'
---

# Revisão de Código - Banco Oracle PL/SQL (Solus Saúde)

## Propósito e Escopo

Revisar alterações em scripts de banco de dados Oracle (`.sql` em `banco/scriptgenerico/packages/`, `banco/campos/`, `banco/dominio/`, `banco/parametros/`, views, procedures, functions e triggers).
O banco é compartilhado simultaneamente por Delphi, SolusWeb e Java. Uma DDL fora do padrão ou um script não idempotente pode quebrar a atualização do **Solus Update** para centenas de operadoras de saúde em produção.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

1. **Criação do Artefato na Primeira Revisão:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão:
     `<appDataDir>\brain\<conversation-id>/review_db_<identificador_pr_ou_script>.md`
   - Forneça `ArtifactMetadata` (`UserFacing: true`, `Summary: ...`).
2. **Atualização Contínua no Mesmo Assunto:**
   - Se o desenvolvedor ajustar o script ou continuarmos discutindo melhorias, refatorações de cursores ou índices para este mesmo chamado, **atualize o mesmo artefato** (`replace_file_content` ou regravação com `ArtifactMetadata`).
   - O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Comunicação no Chat:**
   - No chat, apresente a abertura ("O que ficou bom"), o **Veredito** (Aprovado, Aprovado com Ressalvas ou Requer Alterações), o total de Bloqueadores e o link clicável direto para o Artifact.

---

## Suporte a PRs Mistos (Banco + Aplicação)

Se o PR contiver arquivos de aplicação vinculados ao script de banco (`.php` do SolusWeb, `.pas` do Delphi ou `.java`):
- [MUST] Avalie a coerência entre a alteração no banco e os consumidores na aplicação:
  - Os nomes das colunas e tipos criados batem com os mapeamentos da aplicação?
  - Parâmetros adicionados a packages quebraram chamadores existentes?
- Consolide os achados em um único laudo integrado.

---

## Checklist de Revisão por Severidade

### Bloco 1 - Bloqueadores (Impedem o Merge)

#### 1.1 DDL Fora da `PKG_DDL` e Idempotência
- **DDL Direta Proibida:** `CREATE TABLE`, `ALTER TABLE` ou `CREATE INDEX` soltos em scripts de versão: **Bloqueio Absoluto**.
  - No ecossistema Solus, toda alteração de esquema estrutural deve obrigatoriamente ser executada através da package corporativa `pkg_ddl.*` (ex: `pkg_ddl.adiciona_coluna`, `pkg_ddl.cria_tabela`, `pkg_ddl.cria_indice`) dentro de um bloco `begin ... end;`. Isso garante idempotência caso o Solus Update precise reexecutar o script.
- **Coluna Sem Descrição:** Toda coluna adicionada via `pkg_ddl.adiciona_coluna` deve conter uma descrição significativa no parâmetro de comentário. Descrições vazias ou genéricas (`'campo'`, `'novo'`) são bloqueadas, pois alimentam o dicionário de dados do ERP.

#### 1.2 Regras Estruturais Oracle
- **Limite de 30 Caracteres:** Nomes de tabelas, colunas, views, sequences, triggers, constraints, packages ou procedures com mais de **30 caracteres**: **Bloqueio**. O Oracle corporativo não suporta identificadores longos em versões homologadas.
- **Encoding Obrigatório:** Arquivos `.sql` do repositório `banco` DEVEM ser codificados em **ANSI / Windows-1252**. Arquivos salvos em UTF-8 corrompem acentuação e quebram na execução pelo utilitário de atualização.

#### 1.3 Sintaxe SQL e Segurança
- **Sintaxe ANSI Proibida:** Uso de `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN` ou `ON` em queries e views nativas é vedado pelo padrão corporativo. Devem ser substituídos pela junção tradicional por vírgula no `FROM`, filtros no `WHERE` e outer join com `(+)`.
- **SQL Injection em SQL Dinâmico:** Uso de `EXECUTE IMMEDIATE` concatenando variáveis diretamente: **Bloqueio**. Valores devem ser parametrizados com a cláusula `USING`. Identificadores dinâmicos exigem validação em allowlist.
- **`SELECT INTO` Avulso:** Todo comando `SELECT ... INTO` deve obrigatoriamente possuir tratamento de exceções para `NO_DATA_FOUND` e `TOO_MANY_ROWS`. Consultas soltas sem tratamento derrubam a transação com erro não tratado.
- **`COMMIT` / `ROLLBACK` Indevidos:** Proibido executar `COMMIT` ou `ROLLBACK` dentro de Triggers ou Funções que possam ser consumidas em instruções SQL (gera erro `ORA-14552`).

---

### Bloco 2 - Importante (Performance e Concorrência)

- **Queries Sem Índice em Tabelas Críticas:** Consultas pesadas em tabelas de alto volume (`HSSATEN`, `HSSCONT`, `HSSUSUA`, `FATURA`, `GUIATISS`) sem cláusula `WHERE` cobrindo índices existentes.
- **DML em Loop Cursor:** Execução de `INSERT`/`UPDATE` dentro de loops `FOR r IN cursor LOOP` linha a linha. Em rotinas de alto processamento (faturamento/mensalidade), exigir `BULK COLLECT` com `FORALL`.
- **Triggers com Lógica Pesada:** Triggers contendo consultas complexas ou chamadas a outras packages, gerando risco de *mutating table* (`ORA-04091`) e gargalos de concorrência.

---

### Bloco 3 - Sugestões e Melhorias Oportunistas

- **Sugestões:** Padronização de nomes de variáveis PL/SQL (`v_`, `c_`), formatação de blocos sem reformatar arquivos inteiros para não poluir o git blame.
- **Melhorias Oportunistas (Pré-existentes):** Tratar cursores abertos que não eram fechados no código antigo da package tocada. **Nunca bloqueia o PR**.

---

## Formato Padrão do Laudo de Revisão (Artefato)

```markdown
# Laudo de Revisão de Código - PL/SQL Oracle

**Alvo:** <Branch / PR / Script .sql>
**Data:** <Data da análise>
**Veredito:** [Aprovado] | [Aprovado com Ressalvas] | [Requer Alterações]

## 1. O que ficou bom
- script.sql:linha - Ponto positivo real confirmado no script.

## 2. Achados de Revisão (Ordenados por Severidade)

### [Bloqueador] script.sql:123 - Resumo do problema
* **Por quê:** Consequência concreta (ex: quebra do Solus Update por DDL direta, ORA-00972 nome > 30 chars).
* **Correção Recomendada:**
```sql
-- Trecho PL/SQL ajustado com pkg_ddl ou sintaxe Oracle
```
* **Texto sugerido para o comentário do GitHub:**
```markdown
`script.sql:123`: <Explicação em 2 a 4 linhas no imperativo, pronta para colar no PR>
```

## 3. PRs e Consumidores na Aplicação (Delphi / PHP / Java)
(Análise de compatibilidade com os chamadores das packages/views)

## 4. Fechamento e Próximos Passos
- Veredito final justificado.
```
