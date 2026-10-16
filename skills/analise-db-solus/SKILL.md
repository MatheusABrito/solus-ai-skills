---
name: analise-db-solus
description: >-
  Use esta skill sempre que o usuário solicitar uma análise detalhada de objetos de banco de dados (packages, procedures, funções, triggers, tabelas ou views) no repositório do ERP Solus Saúde, ou quando desejar avaliar a criação de novos scripts de migração estrutural (campos/).
---

# Análise de Objetos de Banco de Dados - ERP Solus Saúde

Esta skill define o padrão de excelência para a realização de análises estruturais de objetos PL/SQL no repositório Solus Saúde. Ela garante que toda análise ajude o usuário a tomar decisões seguras sobre reutilização de código e siga os padrões inegociáveis do ecossistema.

## Ciclo de Vida do Artefato (Regra Mandatória)

Toda execução desta skill deve seguir estritamente o ciclo de vida de **Artifacts**:
1. **Criação do Artefato na Primeira Análise:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão: `<appDataDir>\brain\<conversation-id>/analise_db_<nome_do_objeto>.md`.
   - Utilize a ferramenta de escrita com os metadados de artefato apropriados (`ArtifactMetadata`).
2. **Manutenção e Atualização Contínua no Mesmo Assunto:**
   - Se o usuário e o assistente continuarem discutindo o mesmo objeto/package/procedure/tabela na conversa (ex: detalhamento de cursores, criação de migration DDL, refatoração de performance), **NUNCA gere respostas soltas fragmentadas no chat nem crie novos artefatos desnecessários**.
   - **Atualize o Artefato Existente** via edição de arquivo (`replace_file_content` ou regravação com `ArtifactMetadata`), enriquecendo as seções com as novas conclusões e scripts propostos. O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Apresentação no Chat:**
   - Não despeje a análise completa no chat.
   - Apresente no chat apenas a visão geral executiva, regras críticas identificadas e o link clicável absoluto `[Visualizar Análise Completa (Artifact)](file:///...)`.

---

## Estrutura Obrigatória do Documento de Análise

Toda análise solicitada pelo usuário deve ser formalizada ou atualizada no artefato Markdown (.md) com a seguinte estrutura:

### 1. Visão Geral e Arquitetura do Objeto
*   **Finalidade do Objeto**: O que ele resolve no ecossistema e qual seu domínio de negócio (ex: comercial, faturamento, infraestrutura DDL).
*   **Idempotência e Segurança**: Como o objeto garante execuções repetidas sem falhar ou causar inconsistências na base de dados.
*   **Regra Inegociável Associada**: Se houver alguma regra específica do repositório vinculada (ex: uso obrigatório de `pkg_ddl.*` para modificações, triggers com checagem de logs, etc.).

### 2. Catálogo de Recursos Disponíveis (Tabela)
Apresente uma tabela consolidada dividida em categorias funcionais das procedures e functions expostas na especificação do objeto.
A tabela deve conter:
*   `Procedure / Function`: Nome exato do método.
*   `Descrição`: Resumo claro de sua finalidade e comportamento.
*   `Link no Código`: Link clicável absoluto no formato `file:///` apontando diretamente para a linha de definição no corpo (body) ou especificação do arquivo.

### 3. Análise Detalhada de Métodos Críticos
*   Escolha os 2 ou 3 métodos de maior impacto ou complexidade do objeto.
*   Explique a lógica interna do algoritmo (ex: cursores consultando views do dicionário de dados Oracle, rotinas de cálculo ou tratamento de exceções específicas).
*   Utilize diagramas Mermaid para fluxos complexos se necessário.

### 4. Guia de Decisão: Criar ou Reutilizar?
Ofereça um roteiro lógico para o usuário decidir entre:
1.  **Reutilizar**: Indique exatamente quais procedures e parâmetros já existentes cobrem a necessidade dele.
2.  **Criar Nova Rotina**: Caso seja necessário criar, indique o local correto (ex: se é DDL geral fica em `pkg_ddl`, se é lógica de faturamento fica em `pkg_faturamento`) de forma que as regras do repositório não sejam violadas.

### 5. Boas Práticas e Regras do Repositório
Lembrete dos padrões operacionais para alteração ou utilização do objeto analisado:
*   Codificação ANSI / Windows-1252.
*   Não reformatar código existente.
*   Não criar arquivos em diretórios legados.

---

## Procedimento para Realizar a Análise

1.  **Leitura do Código Fonte**: Use as ferramentas para ler a especificação e o corpo do arquivo SQL completo utilizando codificação Windows-1252.
2.  **Mapeamento de Linhas**: Identifique as linhas de início de cada método importante para usar nos links.
3.  **Criação do Artefato**: Grave a análise na pasta de artefatos da conversa sob um nome descritivo (ex: `analise_pkg_ddl.md`).
4.  **Responda ao Usuário**: Indique a conclusão da análise, compartilhe o link do artefato gerado no formato `file:///` e faça perguntas de direcionamento para os próximos passos.
