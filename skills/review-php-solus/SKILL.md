---
name: review-php-solus
description: 'Revisão de código de SolusWeb (PHP 7 procedural + Oracle OCI8 + solusweb_5_0/MVC), linha separacao ou develop. Verifica SQL injection em Query/addParam, autenticação, sessão, CSRF, IDOR, LGPD, mistura de camadas, performance Oracle e caminhos de assets. Suporta PRs mistos com banco (.sql).'
when_to_use: 'Use ao revisar diff, PR, pull request, branch ou arquivos PHP (.php, .html, .js) do SolusWeb ("revisa esse PR", "code review php", "olha esse diff", "pode mergear?"). Se o PR contiver arquivos de banco (.sql), esta skill também analisa as regras de PL/SQL de forma integrada.'
---

# Revisão de Código - SolusWeb (PHP)

## Propósito e Escopo

Revisar alterações em arquivos `.php`, `.htm`, `.html`, `.css`, `.js` do repositório **SolusWeb** (módulos clássicos como `empresa/`, `usuario/`, `prestador/`, `comum/` e MVC `solusweb_5_0/`).
O sistema gerencia dados de saúde regulados por ANS, TISS e LGPD: uma falha aqui pode vazar dados de pacientes, permitir acesso indevido (IDOR) ou comprometer o faturamento.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

1. **Criação do Artefato na Primeira Revisão:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão:
     `<appDataDir>\brain\<conversation-id>/review_php_<identificador_pr_ou_arquivo>.md`
   - Forneça `ArtifactMetadata` (`UserFacing: true`, `Summary: ...`).
2. **Atualização Contínua no Mesmo Assunto:**
   - Se o desenvolvedor corrigir pontos do código ou se continuarmos discutindo os achados e refatorações deste mesmo PR/arquivo na sessão, **atualize o mesmo artefato** (`replace_file_content` ou regravação com `ArtifactMetadata`).
   - O artefato deve permanecer como o laudo vivo e consolidado da revisão.
3. **Comunicação no Chat:**
   - No chat, apresente apenas a abertura ("O que ficou bom"), o **Veredito** (Aprovado, Aprovado com Ressalvas ou Requer Alterações), o total de Bloqueadores e o link clicável:
     `[Visualizar Laudo Completo de Code Review (Artifact)](file:///...)`

---

## Suporte a PRs Mistos (PHP + Banco Oracle)

Se o PR ou conjunto de arquivos contiver scripts de banco de dados (`.sql` em `banco/` ou migrações):
- [MUST] Aplique também os critérios de PL/SQL:
  - DDL exclusivamente via `PKG_DDL` (idempotência no Solus Update);
  - Proibição de sintaxe ANSI JOIN (`INNER/LEFT JOIN`);
  - Limite de 30 caracteres para nomes de objetos Oracle;
  - Encoding ANSI/Windows-1252 nos arquivos `.sql`.
- Consolide os achados de PHP e Banco no mesmo laudo de revisão.

---

## Checklist de Revisão por Severidade

### Bloco 1 - Bloqueadores (Impedem o Merge)

#### 1.1 SQL Injection e Sintaxe Oracle
- **Concatenação em SQL:** Qualquer valor concatenado ou interpolado diretamente na query, mesmo numérico e mesmo vindo de `$_SESSION`: **Bloqueio**.
  - No padrão clássico: usar `$sql->addParam(":nome", $valor)` antes de `$sql->executeQuery()`.
  - No TORM (`solusweb_5_0`): usar `where(["COL = ?", $valor])`. Interpolação no array é bloqueio.
  - Identificador dinâmico (tabela ou coluna vinda do request) exige allowlist rígida.
- **Sintaxe ANSI Proibida:** Uso de `INNER JOIN`, `LEFT JOIN`, `RIGHT JOIN` ou `ON` em SQL nativo é estritamente proibido no padrão corporativo da Solus Saúde. Exige junção por vírgula no `FROM`, filtros no `WHERE` e outer join com `(+)`.

#### 1.2 Autenticação, Sessão, CSRF e IDOR
- **Bootstrap de Sessão:** O arquivo novo possui `$seg->secureSessionStart()` e `require ".../comum/sessao.php"`? Sem isso a página fica exposta publicamente sem login.
- **Validação de Área:** A área correta é verificada (`$_SESSION['areaPrestador']`, `$_SESSION['areaEmpresa']`, `$_SESSION['areaUsuario']`)?
- **CSRF Token:** No `solusweb_5_0`, chamadas POST/PUT/DELETE devem validar `CSRFToken::validaRequest()`.
- **IDOR (Insecure Direct Object Reference):**
  - A query filtra pelo ID do usuário autenticado na sessão (`$_SESSION['id_usuario']`, `$_SESSION['id_contratado']`) ou aceita cegamente o ID vindo do request (`$_GET`/`$_POST`)?
  - Acesso a guias, boletos, extratos ou prontuários por ID direto da URL sem validar vínculo com a sessão: **Bloqueio**.
- **VinculoPrestador:** Rotas que recebem `idAtendimento`, `idPaciente`, `idAgenda` ou `idGuia` devem executar `VinculoPrestador` (`exigeAtendimento`, `exigeGuia`, etc.) logo no topo.
  - Trava condicionada ao valor (ex: `if ($id > 0)`) é bloqueio: deixa passar IDs vazios ou negativos sem autorização.
- **Multi-operadora:** Toda consulta deve filtrar a operadora da sessão quando a tabela for multi-empresa.

#### 1.3 LGPD / Segurança de Dados
- **PII em Logs / Telas:** Proibido logar CPF, CNS, nome, data de nascimento, telefone ou prontuário em `error_log`, arquivos de log, `echo`, `var_dump` ou mensagens de erro ao usuário. Utilizar identificadores técnicos (`NNUMEUSUA`).
- **Segredos Hardcoded:** Proibido versionar credenciais, senhas, tokens ou arquivos `.env` e certificados (`.pem`, `.key`).

#### 1.4 Transações e Camadas
- **Transação Pendurada:** Transação aberta (`oci_pconnect`) sem `commit()` ou `rollback()` explícito em **todos** os caminhos (inclusive no bloco `catch`). Como a conexão é persistente, transações abertas travam requisições seguintes.
- **Caminho de Assets Legados Removidos:** Proibido referenciar pastas legadas removidas (`comum/css`, `comum/js`, `comum/bootstrap`). Devem usar `../solusweb_5_0/libraries/...` e `../solusweb_5_0/app/assets/...`.

---

### Bloco 2 - Importante (Bugs Funcionais, Regras e Performance)

- **Loop Infinito em Query:** Laço `while (!$sql->eof())` sem `$sql->next()` dentro do bloco.
- **N+1 Queries:** Execução de consultas SQL dentro de loops `while` ou `foreach`. Deve ser refatorado para consulta única com `IN` ou junção.
- **Reuso de Utilitários:** Proibido reimplementar utilitários que já existem em `comum/classes/` (ex: formatação de CPF/telefone, cálculos de datas, rotinas de boleto, consumo de API interna via `API.class.php`).
- **Listagens Sem Paginação:** Consultas de grandes volumes sem paginação ou sem filtro obrigatório.
- **Comparação de Datas:** Comparação de datas como string (`TO_CHAR`) no `WHERE` impedindo uso de índices no Oracle.

---

### Bloco 3 - Sugestões e Melhorias Oportunistas

- **Sugestões:** Nomenclatura, legibilidade, comentários desnecessários, substituição de `SELECT *` por projeção explícita de colunas.
- **Melhorias Oportunistas (Pré-existentes):** Problemas que já existiam antes da alteração na rotina tocada. **Nunca bloqueiam o PR**, mas podem ser sugeridos educadamente.

---

## Formato Padrão do Laudo de Revisão (Artefato)

O artefato gerado deve conter a seguinte estrutura:

```markdown
# Laudo de Revisão de Código - SolusWeb

**Alvo:** <Branch / PR / Arquivos>
**Data:** <Data da análise>
**Veredito:** [Aprovado] | [Aprovado com Ressalvas] | [Requer Alterações]

## 1. O que ficou bom
- arquivo.php:linha - Ponto positivo real confirmado no código (sem elogios óbvios).

## 2. Achados de Revisão (Ordenados por Severidade)

### [Bloqueador] arquivo.php:123 - Resumo do problema
* **Por quê:** Consequência concreta (ex: vazamento de dados, SQL Injection, trava de sessão).
* **Correção Recomendada:**
```php
// Trecho de código sugerido com a correção
```
* **Texto sugerido para o comentário do GitHub:**
```markdown
`arquivo.php:123`: <Explicação em 2 a 4 linhas no imperativo, pronta para colar no PR>
```

## 3. PRs e Dependências de Banco (.sql)
(Se houver arquivos de banco, incluir os achados de PL/SQL aqui)

## 4. Fechamento e Próximos Passos
- Veredito final justificado.
- Verificação de testes manuais e comandos necessários.
```
