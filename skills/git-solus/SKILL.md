---
name: git-solus
description: 'Padrão corporativo de Git da Solus Saúde para nomenclatura de branches e mensagens de commit, com checagem automática pré-commit via skills de Code Review por stack (PHP, Delphi, PL/SQL, React). Branches em feature/(123.456)descricao ou hotfix/(123.456)descricao. Commits em Conventional Commits SEM escopo (ex: "feat: ..." ou "fix: ..."), em português, até 72 caracteres e sem ponto final.'
when_to_use: 'Use sempre que o usuário pedir para commitar, gerar mensagem de commit ("como commitar isso?", "gera o commit", "faz o commit"), criar ou nomear branch ("cria a branch", "qual nome da branch?"), preparar Pull Request, ou verificar conformidade do Git e pré-commit com o padrão Solus Saúde.'
allowed-tools: Read Grep Glob Bash(git diff:*) Bash(git log:*) Bash(git status:*) Bash(git branch:*) Bash(git checkout:*) Bash(git commit:*) Bash(git push:*)
---

# Padrão Corporativo Git - Solus Saúde

Esta skill define as convenções obrigatórias e inegociáveis de **Branches**, **Commits** e **Pull Requests** da Solus Saúde, garantindo compatibilidade com o CI, rastreabilidade com o Businessmap e histórico limpo.

---

## 1. Padrão Obrigatório de Branch

Na Solus Saúde são aceitos **apenas dois padrões** para branches de trabalho:

```
feature/(<numero_do_chamado>)descricao-curta-em-pt-br-com-hifen
hotfix/(<numero_do_chamado>)descricao-curta-em-pt-br-com-hifen
```

### Regras Mandatórias de Branch:
1. **Apenas 2 Tipos:**
   - `feature/`: Para novos desenvolvimentos, evoluções e requisitos novos.
   - `hotfix/`: Para correções de bugs, defeitos e incidentes (críticos ou não).
   - [MUST NOT] `fix/` e `bugfix/` **NÃO EXISTEM** como tipo de branch. Correções usam **sempre** `hotfix/`.
2. **Número do Chamado Entre Parênteses:**
   - O número do chamado fica colado ao tipo: `(123.456)`.
   - Se a tarefa não possuir chamado vinculado no Businessmap, utilize obrigatoriamente `(0)`.
   - Apenas dígitos e pontos dentro dos parênteses (ex: `(142.890)`, `(0)`). Proibido prefixos como `(SOLUS-123)`.
3. **Descrição:**
   - Toda em minúsculas, separada por hífens, sem espaços e sem acentos/caracteres especiais.
   - Curta e autoexplicativa (módulo e ação).

### Exemplos de Branch:
- `feature/(145.890)adiciona-emissao-recibo-fatura`
- `hotfix/(142.110)corrige-validacao-titular-fatura-unimed`
- `feature/(0)reformula-layout-login-empresa`
- `hotfix/(150.320)trata-nulo-comprovante-pagamento`

> [!WARNING]
> O CI fecha automaticamente o PR e apaga a branch caso o nome fuja dessa convenção.

---

## 2. Padrão Obrigatório de Commit

Os commits seguem a especificação [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), **com a regra estrita da Solus Saúde: SEM ESCOPO ENTRE PARÊNTESES**.

### Estrutura do Commit:

```
<tipo>: <descrição em minúsculas>
```

- [MUST NOT] **Não utilizar escopo entre parênteses.**
  - **Incorreto:** `feat(lang): adiciona suporte a inglês`
  - **Incorreto:** `fix(fatura): corrige cálculo de juros`
  - **Correto:** `feat: adiciona suporte a ingles`
  - **Correto:** `fix: corrige calculo de juros da fatura`
- **Tipos Permitidos:**
  - `feat`: Novo recurso ou funcionalidade para o usuário.
  - `fix`: Correção de bug no sistema (`fix` é válido no commit; a proibição de `fix` é apenas no nome da branch).
  - `refactor`: Refatoração de código que não corrige bug nem adiciona funcionalidade.
  - `perf`: Mudança de código que melhora performance.
  - `style`: Formatação, ponto e vírgula, indentação (sem alteração de lógica).
  - `test`: Adição ou correção de testes automatizados.
  - `docs`: Alteração exclusivamente em documentação (`.md`, comentários).
  - `chore`: Atualização de tarefas de build, pacotes, dependências sem alterar código de produção.
  - `ci`: Alteração em arquivos e scripts de CI/CD (GitHub Actions, pipelines).
  - `build`: Alterações que afetam o sistema de build ou dependências externas (Composer, Yarn, npm, Maven).
- **Descrição:**
  - Em **português (pt-br)**, tudo em minúsculas.
  - Verbo no presente/imperativo ("corrige", "adiciona", "remove", "ajusta", "trata").
  - **Sem ponto final** no título.
  - **Limite Máximo:** 72 caracteres na primeira linha (mire em 50 a 65 caracteres).
- **Breaking Change:**
  - Caso introduza mudança que quebre compatibilidade, insira `!` antes dos dois pontos:
    `feat!: altera estrutura do payload de retorno da api de guias`

---

---

## 3. Padrão de Pull Request (PR) - Sempre em Modo Draft

Ao abrir Pull Request no GitHub:
1. **Modo Rascunho Obrigatório (`--draft`):**
   - O PR deve **sempre ser criado no modo Draft**, garantindo que não seja mergeado prematuramente antes da homologação final e dos testes:
     `gh pr create --draft --title "<tipo>(<chamado>) <descricao>" --body "<conteudo>"`
2. **Título do PR:**
   - `<tipo>(<chamado>) <descrição curta do que muda>`
   - Exemplos:
     - `hotfix(142.110) Corrige validação de titular na fatura Unimed`
     - `feature(145.890) Emissão de recibo na consulta de faturas`
     - `hotfix(0) Tratamento de nulo na impressão do boleto`
   - [MUST] `tipo` é `hotfix` ou `feature`.
   - [MUST] Chamado entre parênteses colado ao tipo (`(123.456)` ou `(0)`).
   - [MUST] Descrição em português, com inicial maiúscula e espaços (sem hífens).
3. **Template Oficial do Corpo do PR (Preenchimento Inteligente):**
   - Preencher a estrutura oficial mantendo as seções intactas:

```markdown
## Descrição

* **Motivação:** <1 a 2 linhas explicando o problema do chamado ou o objetivo da nova feature>.
* **O que foi alterado:**
  - `<arquivo:rotina>`: <resumo objetivo da mudança em 1 linha>.

## Links pertinentes
> *Ex: Evidencia de teste/análise*
- **Chamado:** Businessmap #<numero_do_chamado>
- **Análise / Evidência:** Artifact [`analise_demanda_<numero>.md`](file:///...) gerado na sessão
- **Cenário de Teste:** <Breve resumo da massa/cenário de teste validado>

## PRs relacionados

<!-- Liste os PR's relacionados a este, se aplicável -->
```

> [!IMPORTANT]
> **Regra de PRs Relacionados:** Se não houver PR relacionado, **NÃO mencione nada** (não escreva "Nenhum", "Não aplicável"). Deixe a seção vazia ou apenas com o comentário padrão. Nunca coloque links fictícios de exemplo no PR real.

---

## 4. Repositório SolusWeb: Par de Branches e Vínculo Bidirecional de PRs (develop e separacao)

No repositório `solusweb`, demandas desenvolvidas para a branch `develop` **devem obrigatoriamente ser portadas para a branch `separacao`**:

### Nomenclatura do Par de Branches:
* **Branch base `develop`:** `<tipo>/(<chamado>)descricao`
* **Branch base `separacao`:** `<tipo>/(<chamado>)descricao-Separacao` (mesmo nome com o sufixo `-Separacao`).

### Vínculo Bidirecional Automático entre os PRs:
Quando os PRs das duas branches forem criados no GitHub, o assistente deve vinculá-los automaticamente entre si:
1. **Passo 1 (Criação do PR na `develop`):**
   - Cria o primeiro PR apontando para `develop` em modo draft (`gh pr create --draft ...`).
   - Obtém a URL gerada (ex: `https://github.com/solussaude/solusweb/pull/<numero_develop>`).
2. **Passo 2 (Criação do PR na `separacao`):**
   - Cria o PR da branch `-Separacao` apontando para `separacao` em modo draft.
   - Na seção `## PRs relacionados` deste segundo PR, já insere diretamente a URL do primeiro PR (`develop`).
   - Obtém a URL do segundo PR (ex: `https://github.com/solussaude/solusweb/pull/<numero_separacao>`).
3. **Passo 3 (Atualização do primeiro PR):**
   - Atualiza o corpo do PR da `develop` (`gh pr edit <numero_develop> --body "..."`) inserindo no seu `## PRs relacionados` a URL recém-criada do PR da `separacao`.
4. **Resultado:** Ambos os PRs ficam mutuamente vinculados no GitHub com suas URLs reais, sem trabalho manual.

---

## 5. Fluxo Interativo para Criação de Branch

Ao criar ou sugerir uma nova branch de trabalho, siga este procedimento:

1. **Identificar ou Perguntar o Número do Chamado:**
   - [MUST] Se o usuário não informou o número do chamado na mensagem, **pergunte explicitamente**:
     > *"Qual é o número do chamado no Businessmap para colocarmos nos parênteses `(...)` da branch? (Caso não haja chamado vinculado, usaremos `(0)`)"*
2. **Apresentar 3 Sugestões de Nome de Branch:**
   - Com o contexto da tarefa e o número do chamado definido (ex: `123.456`), apresente **3 opções de branch** formatadas rigorosamente no padrão (`feature/(...)` ou `hotfix/(...)` em minúsculas com hífens).
   - Se for no `solusweb` e o trabalho for na linha `separacao`, adicione o sufixo `-Separacao`:
     ```markdown
     Sugestões para o nome da branch:
     1. hotfix/(123.456)corrige-validacao-titular-fatura
     2. hotfix/(123.456)trata-nulo-despesa-anterior-unimed
     3. hotfix/(123.456)ajusta-filtro-limite-usuario-fatura
     
     Qual opção você prefere (1, 2, 3) ou deseja personalizar a descrição?
     ```
3. **Criação Segura:**
   - Após a escolha, apresente o comando exato e peça autorização:
     `git checkout -b <branch_escolhida>`

---

## 5. Fluxo Interativo para Geração de Commits (com Pré-Commit Review)

Sempre que o usuário pedir para gerar commit, commitar ou preparar envio:

1. **Checagem Pré-Commit da Stack (Skills de Code Review):**
   - Inspecione os arquivos no `git status` e `git diff`.
   - Aplique o checklist da stack correspondente (`review-php-solus`, `review-db-solus`, `review-delphi-solus` ou `review-react-solus`).
   - Se houver **Bloqueadores** (SQL Injection, ANSI JOIN, DDL sem `pkg_ddl`, memory leak), alerte imediatamente antes de sugerir o commit.
2. **Apresentar 3 Sugestões de Mensagem de Commit:**
   - Se não houver bloqueadores (ou se o usuário optar por prosseguir), formule **3 opções de mensagens de commit** no padrão oficial (`<tipo>: <descrição sem escopo, minúsculas, até 72 caracteres, sem ponto final>`):
     ```markdown
     Sugestões de mensagem para o commit:
     1. fix: corrige validacao de titular na fatura unimed
     2. fix: trata nulo na consulta de despesas anteriores
     3. refactor: ajusta filtro de limites de utilizacao na fatura
     
     Qual você prefere (1, 2, 3) ou deseja ajustar a frase?
     ```
3. **Execução Segura:**
   - Após o usuário escolher, apresente o comando exato e solicite autorização explícita:
     `git commit -m "<mensagem_escolhida>"`

---

## 6. Procedimento Seguro de Operação do Agente

O assistente deve sempre seguir o protocolo de segurança ao interagir com o Git:

1. **Leitura Livre:**
   - Comandos de inspeção (`git status`, `git diff`, `git log -n 5`, `git branch`) podem ser executados autonomamente para diagnosticar as alterações e sugerir as mensagens.
2. **Inspeção Ativa do Diff:**
   - Antes de sugerir um commit, examine `git status` e `git diff --staged` (ou `git diff`) para entender exatamente o que foi modificado, rodar o checklist da stack e formular as 3 opções.
3. **Escrita Requer Autorização Explícita:**
   - Comandos que alteram histórico ou criam branches (`git checkout -b`, `git commit`, `git push`, `git merge`, `git rebase`) **DEVEM ser apresentados ao usuário para aprovação explícita**, exibindo o comando exato que será executado.
   - Nunca comite sem o consentimento do usuário.

---

## 5. Tabela Rápida de Conversão (Certo vs. Errado)

| Contexto | Incorreto (Rejeitado) | Correto (Padrão Solus) |
| :--- | :--- | :--- |
| **Branch de Bug** | `fix/corrige-fatura` | `hotfix/(123.456)corrige-calculo-fatura` |
| **Branch de Bug** | `bugfix/(123.456)fatura` | `hotfix/(123.456)corrige-calculo-fatura` |
| **Branch sem ID** | `feature/nova-tela` | `feature/(0)nova-tela-empresa` |
| **Branch com ID** | `feature/(SOLUS-123)tela` | `feature/(123)nova-tela-empresa` |
| **Commit com escopo** | `feat(fatura): cria endpoint` | `feat: cria endpoint de faturamento` |
| **Commit com escopo** | `fix(auth): trata token expirado` | `fix: trata token expirado no login` |
| **Commit com ponto** | `fix: trata nulo na query.` | `fix: trata nulo na query de faturas` |
| **Commit longo** | `feat: implementa nova funcionalidade muito extensa que passa de 72 caracteres no titulo` | `feat: implementa exportacao de relatorio de glosas` |
