---
name: review-delphi-solus
description: 'Revisão de código Delphi (Object Pascal) no padrão corporativo Solus Saúde (APIs Horse, lib_conexao, GBSwagger, VCL desktop). Verifica SQL injection, sintaxe Oracle sem ANSI JOIN, mistura de camadas, gestão de memória (try..finally/Free), encoding UTF-8 com BOM, convenção de nomenclatura L..., begin/end obrigatórios, GUIDs e LGPD. Suporta PRs mistos com banco (.sql).'
when_to_use: 'Use ao revisar diff, PR, pull request, branch ou arquivos Delphi (.pas, .dfm, .dpr) de repositórios Solus Saúde ("revisa esse PR delphi", "code review delphi", "olha essa unit", "pode mergear?"). Se o PR contiver arquivos de banco (.sql), esta skill também analisa as regras de PL/SQL de forma integrada.'
---

# Revisão de Código - Delphi Solus (Object Pascal)

## Propósito e Escopo

Revisar alterações em arquivos `.pas`, `.dfm` e `.dpr` de sistemas Solus Saúde (APIs modernas em Delphi/Horse + `lib_conexao` ou telas VCL legadas do ERP).
O sistema processa regras de faturamento de planos de saúde, prontuários, autorizações e guias médicas. Uma falha pode ocasionar vazamento de dados de saúde (LGPD), travar o servidor por vazamento de memória ou corromper dados financeiros.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

1. **Criação do Artefato na Primeira Revisão:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão:
     `<appDataDir>\brain\<conversation-id>/review_delphi_<identificador_pr_ou_unit>.md`
   - Forneça `ArtifactMetadata` (`UserFacing: true`, `Summary: ...`).
2. **Atualização Contínua no Mesmo Assunto:**
   - Se o desenvolvedor ajustar o código ou continuarmos discutindo melhorias, refatorações ou correções nesta unit/PR, **atualize o mesmo artefato** (`replace_file_content` ou regravação com `ArtifactMetadata`).
   - O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Comunicação no Chat:**
   - No chat, apresente a abertura ("O que ficou bom"), o **Veredito** (Aprovado, Aprovado com Ressalvas ou Requer Alterações), o total de Bloqueadores e o link clicável direto para o Artifact.

---

## Suporte a PRs Mistos (Delphi + Banco Oracle)

Se o PR ou alteração contiver scripts de banco de dados (`.sql` em `banco/` ou migrações estruturais):
- [MUST] Aplique conjuntamente as regras de PL/SQL:
  - DDL exclusivamente via `PKG_DDL` (idempotência no Solus Update);
  - Proibição de ANSI JOIN (`INNER/LEFT JOIN`);
  - Limite de 30 caracteres para nomes de tabelas/colunas/procedures;
  - Encoding ANSI/Windows-1252 nos `.sql`.
- Emita um laudo consolidado no mesmo artefato.

---

## Checklist de Revisão por Severidade

### Bloco 1 - Bloqueadores (Impedem o Merge)

#### 1.1 SQL Injection e Sintaxe Oracle
- **Concatenação em SQL:** Queries montadas com concatenação de strings (`'WHERE id = ' + IntToStr(AId)`), mesmo para inteiros: **Bloqueio**. Deve usar parâmetros com bind (`ParamByName(...)` do FireDAC ou RTTI da `lib_conexao`).
- **Sintaxe ANSI Proibida:** Proibido o uso de `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN` ou `ON` em SQL nativo. O padrão corporativo da Solus Saúde exige junção tradicional por vírgula no `FROM`, filtros no `WHERE` e outer join via `(+)`.
- **Query em Controller/Facade:** Queries SQL, `TFDQuery` ou chamadas diretas à conexão dentro de Controllers ou Facades são proibidas. Toda persistência deve residir na camada Model/Repository.

#### 1.2 Gestão de Memória e Recursos
- **Vazamento de Memória (Memory Leak):** Todo objeto instanciado via `.Create` deve ser liberado obrigatoriamente dentro de um bloco `try ... finally` com `.Free` ou `.DisposeOf`. Instanciar objetos sem proteção contra exceções é **Bloqueio**.
- **DataModules Legados:** Proibida a criação de novos `TDataModule` ou ampliação de DataModules existentes com novos componentes `TFDQuery` em código novo (anti-pattern legado).

#### 1.3 Padrões Inegociáveis de Sintaxe e Arquitetura Solus
- **Nomenclatura de Variáveis Locais (`L...`):** Toda variável declarada dentro de métodos deve obrigatoriamente iniciar com `L` (ex: `LDataSet`, `LCpf`, `LTotal`). Atributos de classe usam `F` e parâmetros usam `A` ou `p`.
- **Blocos Condicionais Delimitados (`begin / end`):** Toda instrução `if` e `else` DEVE obrigatoriamente conter `begin` e `end`, mesmo contendo apenas uma linha de execução. Instruções condicionais de linha única soltas são reprovadas.
- **Encoding de Arquivo:** Arquivos `.pas` e `.dpr` DEVEM ser salvos em **UTF-8 com BOM**. Sem BOM, caracteres acentuados corrompem em tempo de execução sem erro de compilação.
- **Exposição de ID Interno:** Na borda das APIs HTTP (Horse), entidades de banco não devem ser expostas diretamente. Devem ser mapeadas para DTOs com GUIDs criptografados, nunca expondo o ID sequencial de negócio.

#### 1.4 LGPD e Segurança
- **PII em Exceções e Logs:** Proibido trafegar dados de pacientes (CPF, nome, CID, exames) em mensagens de `ShowMessage`, `Exception.Create(...)` ou logs de console.

---

### Bloco 2 - Importante (Bugs Funcionais e Performance)

- **Transações Abertas Sem Rollback:** Rotinas que abrem transações no banco (`StartTransaction`) sem bloco `try ... except` garantindo `Rollback` na ocorrência de erro.
- **N+1 em Datasets:** Execução de queries dentro de loops de iteração de datasets (`while not DataSet.Eof do`). Deve ser refatorado para joins ou agregação em memória.
- **Divergência de Contrato Swagger:** Em APIs Horse, endpoints novos ou alterados devem manter as anotações do `GBSwagger` atualizadas e condizentes com os DTOs reais.

---

### Bloco 3 - Sugestões e Melhorias Oportunistas

- **Sugestões:** Legibilidade, formatação sem poluição do git blame, remoção de units não utilizadas na seção `uses`.
- **Melhorias Oportunistas (Pré-existentes):** Inconsistências pré-existentes na rotina tocada que sejam baratas de corrigir (ex: adicionar `try..finally` que faltava há anos no código legado). **Nunca bloqueia o PR**.

---

## Formato Padrão do Laudo de Revisão (Artefato)

```markdown
# Laudo de Revisão de Código - Delphi

**Alvo:** <Branch / PR / Arquivo .pas>
**Data:** <Data da análise>
**Veredito:** [Aprovado] | [Aprovado com Ressalvas] | [Requer Alterações]

## 1. O que ficou bom
- arquivo.pas:linha - Ponto positivo real confirmado no código.

## 2. Achados de Revisão (Ordenados por Severidade)

### [Bloqueador] arquivo.pas:123 - Resumo do problema
* **Por quê:** Consequência concreta (ex: memory leak sob exceção, SQL Injection, sintaxe ANSI proibida).
* **Correção Recomendada:**
```pascal
// Trecho de código Object Pascal sugerido
```
* **Texto sugerido para o comentário do GitHub:**
```markdown
`arquivo.pas:123`: <Explicação em 2 a 4 linhas no imperativo, pronta para colar no PR>
```

## 3. PRs e Dependências de Banco (.sql)
(Se houver arquivos de banco, incluir os achados de PL/SQL aqui)

## 4. Fechamento e Próximos Passos
- Veredito final justificado.
```
