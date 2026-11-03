---
name: abrir-pr
description: >-
  Use esta skill quando o usuário solicitar a criação ou abertura de um Pull Request (PR) no GitHub. Ao iniciar o processo, o primeiro passo obrigatório é mudar para a branch develop, aplicar git pull origin develop e fazer o merge da develop na branch de trabalho atual para confirmar se está atualizada e sem conflitos; em caso de conflito, o agente NÃO deve tentar corrigir, mas sim interromper o fluxo e avisar o usuário para que ele corrija manualmente. Após esse passo sem conflitos, segue estritamente a sequência: identifica repositórios via listar_branches.py e mapear_dependencias.py, trata cadeia de dependências entre bibliotecas (ex: api_*) e módulos consumidores (ex: hss) sem links locais (yarn link), valida compilação via yarn build no projeto alterado (exceto banco), sintetiza contexto geral do chamado, motivação, mudanças e resultados com links de Análise e Evidência de Testes, e abre o PR sempre como Draft via GitHub CLI (gh pr create --draft) com o nome exato da branch de origem como título.
---

# Abertura de Pull Requests (PRs)

Skill especializada em preparar, formatar e abrir Pull Requests (PRs) no GitHub com alto padrão de clareza e rastreabilidade. Ao receber a solicitação de abertura de PR, inicia obrigatoriamente pela sincronização da branch de trabalho com a `develop` atualizada (`git pull origin develop` e `git merge develop`), garantindo que não existam conflitos de merge antes de avançar. Em caso de conflito, interrompe imediatamente e aciona o usuário. Sem conflitos, realiza a busca automatizada entre os repositórios locais para descobrir onde as alterações residem e onde o PR deve ser criado, mapeando a cadeia de dependências entre projetos e gerenciando adequadamente o ciclo de consumo de pacotes (`yarn link` x `package.json`). Utiliza os documentos de **Análise** e **Evidência de Testes** fornecidos pelo usuário para preencher com precisão técnica o contexto geral do chamado (idêntico e repetido em todos os PRs do chamado), a motivação específica do projeto, alterações realizadas e resultados esperados, utilizando o **nome exato da branch de origem como título**, formatação direta em parágrafos com emojis nos cabeçalhos, e abrindo o PR **sempre como Draft**.

---

## Regras Críticas e Restrições (Hard Constraints)

> [!IMPORTANT]
> - **SINCRONIZAÇÃO OBRIGATÓRIA COM DEVELOP E CHECAGEM DE CONFLITOS (PASSO ZERO/INICIAL):**
>   - Antes de qualquer outra ação ou análise, no(s) repositório(s) da alteração, o agente DEVE obrigatoriamente:
>     1. Identificar e registrar a branch de trabalho atual (`<current_branch>`).
>     2. Alternar para a branch `develop`: `git checkout develop`.
>     3. Atualizar a `develop` com o remoto: `git pull origin develop`.
>     4. Retornar para a branch de trabalho: `git checkout <current_branch>`.
>     5. Executar o merge da `develop` na branch de trabalho: `git merge develop`.
>   - **REGRA INEGOCIÁVEL DE CONFLITO:** Em caso de conflito de merge (`CONFLICT`), **o agente NUNCA deve tentar resolver os conflitos**. O agente DEVE interromper o fluxo imediatamente, manter o repositório em estado seguro e avisar o usuário de forma clara, listando exatamente os arquivos conflitantes para que o próprio usuário resolva os conflitos manualmente. Somente após a confirmação de que o merge foi finalizado sem conflitos o agente pode prosseguir com os passos seguintes.
> - **BUSCA E MAPEAMENTO AUTOMÁTICO DE REPOSITÓRIOS:** Ao receber o nome de uma branch ou número de chamado, SEMPRE execute previamente o script `C:\Users\felipe\Downloads\listar_branches.py` (ou o fallback bundled `C:\Users\felipe\.gemini\config\skills\abrir-pr\scripts\listar_branches.py`) informando o trecho com `--titulo "<trecho_ou_numero>"`. Isso identifica com precisão em quais repositórios locais/remotos a branch existe e se já possui PR associado. Se múltiplos repositórios forem identificados, utilize `C:\Users\felipe\Downloads\mapear_dependencias.py` para inspecionar dependências e definir a ordem dos PRs.
> - **CADEIA DE DEPENDÊNCIAS DE PACOTES (LIB ➔ CONSUMIDOR / `yarn link`):**
>   - Durante o desenvolvimento local, é comum utilizar `yarn link` para conectar bibliotecas (ex: `api_notafiscal`, `lib_*`, `comum`, `nfse`) aos módulos consumidores (ex: `hss`). Porém, **o CI do GitHub Actions não possui acesso a symlinks locais**.
>   - Se o chamado exigir PR no módulo consumidor (ex: `hss`):
>     1. O `package.json` do consumidor DEVE apontar formalmente para a branch remota da biblioteca (ex: `"api_notafiscal": "https://github.com/solussaude/api_notafiscal#hotfix/(564.xxx)..."`).
>     2. Execute `yarn install` no consumidor para atualizar o lockfile.
>     3. Se for **somente atualização de dependências**, padronize a mensagem de commit obrigatoriamente como: `:package: chore: atualizando dependencias`.
>     4. Execute `yarn build` no consumidor garantindo que a compilação passe com a dependência remota e sem depender de `yarn link`.
>     5. Abra SEMPRE primeiro o PR da biblioteca (gerando sua URL) e em seguida o PR do consumidor, incluindo o PR da biblioteca na seção `## 🔄 PRs Relacionados`.
>   - Se a alteração for **apenas na biblioteca** e o consumidor foi usado apenas para testar via `yarn link`: abra o PR da biblioteca e alerte o usuário sobre a necessidade posterior de gerar release/versão para consumo no módulo.
> - **VALIDAÇÃO DE BUILD PRÉVIA (`yarn build`):** Sempre antes de efetuar a abertura do Pull Request, execute `yarn build` no diretório raiz do projeto que foi alterado para garantir que a compilação esteja 100% íntegra. **EXCEÇÃO:** Não execute o build quando as alterações forem exclusivamente no repositório de banco de dados (`banco`).
> - **TÍTULO DO PR DEVE SER O NOME DA BRANCH:** O título do Pull Request DEVE ser **SEMPRE o nome exato da branch de origem (head)** (ex: `hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL` ou `feature/(123.456)descricao-da-feature`). NUNCA altere, resuma ou formate o título com prefixos diferentes do nome da branch.
> - **SEMPRE ABRIR COMO DRAFT:** Todo Pull Request DEVE ser aberto obrigatoriamente no modo **Draft** (utilizando a flag `--draft` do `gh pr create`).
> - **ESTRUTURA DE TEXTO DIRETO E CONTEXTO GERAL UNIFICADO:** As seções de `Contexto Geral do Chamado`, `Motivação e Contexto`, `Mudanças Realizadas` e `Resultado` devem ser escritas diretamente em texto/parágrafos claros (sem formatação de blockquotes `>` ou itálico desnecessário).
>   - O bloco `### 📌 Contexto Geral do Chamado` fica posicionado logo no início de `## 📝 Descrição`, antes de `### 🎯 Motivação e Contexto`.
>   - Esse texto é elaborado a partir dos documentos de **Análise** e **Evidência de Testes** e deve explicar o motivo principal pelo qual as alterações estão sendo feitas.
>   - **REGRA DE REPETIÇÃO DO CONTEXTO GERAL:** Este bloco **deve se repetir exatamente igual em todos os PRs** vinculados ao chamado (seja banco, biblioteca ou consumidor), para que qualquer pessoa que visualize qualquer um dos PRs tenha o entendimento geral e unificado do chamado.
> - **OBRIGATORIEDADE DOS LINKS DE CONTEXTO:** Os links para os documentos de **Análise** e **Evidência de Testes** fornecidos pelo usuário DEVEM ser anexados nos campos correspondentes da seção `## 🔗 Links Importantes` com os marcadores de ícone (`- 📄 **[Análise](URL)**` e `- 🧪 **[Evidência de testes](URL)**`). Se o usuário não fornecer algum dos links, solicite-os antes de criar o PR.
> - **SEÇÃO DE PRS RELACIONADOS CONDICIONAL:**
>   - Se houver PRs relacionados identificados (ex: alterações conjuntas em biblioteca e consumidor, `banco` e `hss`, ou links informados), liste-os na seção `## 🔄 PRs Relacionados`.
>   - Se **NÃO** houver PRs relacionados, a seção inteira `## 🔄 PRs Relacionados` e o seu divisor `---` DEVEM ser **completamente removidos** do corpo do PR.
> - **CONFERÊNCIA DE BRANCHES E COMMITS:** Nunca abra um PR sem antes validar qual é a branch de origem (head) e a branch de destino (base), e certificar-se de que todos os commits locais foram devidamente enviados ao repositório remoto (`git push`).

---

## Padrão de Emojis para Commits

Ao montar o commit ou analisar o histórico da branch:

| Emoji | Prefixo | Significado / Uso |
|:---:|:---|:---|
| 🐛 | `:bug: fix:` | Correção de bug / problema |
| ✨ | `:sparkles: feat:` | Nova funcionalidade ou recurso |
| 📦 | `:package: chore: atualizando dependencias` | Padrão obrigatório quando o commit for somente atualização de dependências (`package.json`/`yarn.lock`) |
| 📦 | `:package: build:` / `chore:` | Demais ajustes de dependências, pacotes ou build |
| 💄 | `:lipstick: style:` | Ajustes puramente visuais, CSS ou UI |
| 🎨 | `:art: format:` / `style:` | Melhoria na estrutura, organização ou formatação do código |
| ♻️ | `:recycle: refactor:` | Refatoração de código sem alteração de comportamento |
| ⚡ | `:zap: perf:` | Melhoria de performance |
| 🧪 | `:test_tube: test:` | Adição ou correção de testes |

---

## Template Obrigatório do Pull Request

### Título do PR
O título do Pull Request é **obrigatoriamente o nome exato da branch de origem (head)**:
```text
<nome_exato_da_branch_de_origem>
```

### Corpo (Body) do PR

```markdown
## 📝 Descrição

### 📌 Contexto Geral do Chamado
<Visão geral do chamado e do motivo principal da alteração, sintetizada com base nos documentos de Análise e Evidência de Testes. Este bloco deve ser idêntico e se repetir em todos os PRs do chamado>

### 🎯 Motivação e Contexto
<Contexto do problema ou necessidade de negócio extraído do documento de Análise>

### 🛠️ Mudanças Realizadas
<Resumo claro e técnico das alterações implementadas no código>

### ✨ Resultado
<Comportamento do sistema após a alteração, validado com base no documento de Evidência de Testes>

---

## 🔗 Links Importantes
- 📄 **[Análise](<URL_DO_DOCUMENTO_DE_ANALISE>)**
- 🧪 **[Evidência de testes](<URL_DO_DOCUMENTO_DE_EVIDENCIAS>)**

---

## 🔄 PRs Relacionados
* <URL_OU_NUMERO_DO_PR_RELACIONADO>
```

> [!NOTE]
> Caso não existam PRs relacionados, omita a seção `## 🔄 PRs Relacionados` e a linha divisória `---` anterior a ela.

---

## Procedimento Passo a Passo

### Passo 1: Sincronização Obrigatória com a `develop` e Checagem de Conflitos

Ao receber a solicitação de abertura de PR, o **primeiro passo obrigatório** a ser executado em cada repositório afetado pelas alterações é certificar-se de que a branch de trabalho está em sincronia com a `develop` mais recente e sem nenhum conflito de merge:

1. **Identificação da Branch de Trabalho Atual:**
   Verifique qual é a branch de trabalho atual no repositório:
   ```bash
   git branch --show-current
   ```
   *(Guarde esse nome como `<current_branch>`)*.

2. **Troca e Atualização da `develop`:**
   Alterne para a branch `develop` e puxe as alterações mais recentes do repositório remoto:
   ```bash
   git checkout develop
   git pull origin develop
   ```

3. **Retorno e Merge na Branch de Trabalho:**
   Retorne para a branch de trabalho e aplique o merge da `develop`:
   ```bash
   git checkout <current_branch>
   git merge develop
   ```

4. **Tratamento Crítico de Conflitos (Interrupção Obrigatória):**
   - **Caso ocorra conflito de merge (`CONFLICT`):**
     - ⚠️ **O AGENTE NÃO DEVE TENTAR CORRIGIR O CONFLITO.** É expressamente proibido ao agente alterar arquivos conflitantes, tentar resolver marcadores `<<<<<<<` / `>>>>>>>`, fazer `git add` ou forçar o merge.
     - **Ação:** Interrompa imediatamente o fluxo da skill e alerte o usuário de forma clara e visível, listando exatamente quais arquivos apresentaram conflito de merge com a `develop`, para que o próprio usuário realize a resolução manual.
   - **Caso o merge ocorra sem conflitos (ou já esteja atualizado):**
     - Se um commit de merge foi gerado localmente, envie a atualização para o remoto:
       ```bash
       git push origin <current_branch>
       ```
     - Prossiga estritamente para o **Passo 2** em diante.

---

### Passo 2: Busca e Identificação de Repositórios e Branches

Ao receber o nome da branch ou o número do chamado:

1. **Extração do Termo de Busca:**
   - Obtenha o número do chamado (ex: `564.823` a partir de `hotfix/(564.823)AJUSTE-EM-DATA-LIMITE...`) ou o próprio nome da branch.

2. **Execução de `listar_branches.py`:**
   Execute o script em Python para inspecionar em paralelo os repositórios locais e seus remotos:
   ```powershell
   python "C:\Users\felipe\Downloads\listar_branches.py" --titulo "<trecho_ou_numero>"
   ```
   *(Caso o arquivo não esteja no Downloads, utilize o fallback `C:\Users\felipe\.gemini\config\skills\abrir-pr\scripts\listar_branches.py`)*.

3. **Interpretação do Retorno:**
   - O script lista cada repositório onde a branch foi localizada, o commit atual e o status do PR (`sem PR`, `OPEN`, `DRAFT`, `MERGED`, etc.).
   - Identifique quais repositórios necessitam de abertura de PR (`sem PR`).
   - Verifique os vínculos diretos via `package.json` entre os repositórios encontrados.

4. **Mapeamento de Dependências com `mapear_dependencias.py`:**
   - Se houver múltiplos repositórios ou suspeita de dependência entre pacotes (ex: alteração em `api_notafiscal` que é consumida por `hss`), execute:
     ```powershell
     python "C:\Users\felipe\Downloads\mapear_dependencias.py"
     ```
     *(Fallback: `C:\Users\felipe\.gemini\config\skills\abrir-pr\scripts\mapear_dependencias.py`)*.
   - Isso mapeia quem depende de quem, determinando a **ordem correta de abertura dos PRs**.

---

### Passo 3: Tratamento de Cadeia de Dependências (`yarn link` x `package.json`)

Caso uma biblioteca interna tenha sido alterada (ex: `api_notafiscal`) e esteja sendo consumida por um módulo (ex: `hss`):

1. **Verificação de `yarn link` Ativo:**
   - Se o módulo consumidor estava com `yarn link` ativo para testes locais, lembre-se: **o CI do GitHub Actions não compila via `yarn link`**.
2. **Atualização da Dependência no Consumidor:**
   - Se o módulo consumidor (`hss`) também possui branch para o chamado:
     - No `package.json` do consumidor, aponte a dependência para a branch remota:
       ```json
       "api_notafiscal": "https://github.com/solussaude/api_notafiscal#<nome-da-branch>"
       ```
     - Execute `yarn install` no consumidor para atualizar o lockfile.
     - **Padrão de Commit para Dependências:** Se a alteração no repositório for estritamente a atualização de pacotes (`package.json` / `yarn.lock`), faça o commit com a mensagem padronizada:
       ```bash
       git commit -m ":package: chore: atualizando dependencias"
       ```
3. **Ordem de Abertura:**
   - **1º:** Abra o PR da Biblioteca (ex: `api_notafiscal`).
   - **2º:** Obtenha a URL do PR gerado para a Biblioteca.
   - **3º:** No PR do Consumidor (`hss`), insira a URL do PR da biblioteca na seção `## 🔄 PRs Relacionados`.

---

### Passo 4: Coleta de Dados e Identificação de Branches
1. Em cada repositório alvo:
   - **Branch de Origem (Head):** Nome exato da branch de origem (ex: `hotfix/(564.823)AJUSTE-EM-DATA-LIMITE-DE-COBRANCA-AO-MIGRAR-BENEFICIARIO`). **O nome desta branch será o título do PR.**
   - **Branch de Destino (Base):** Branch alvo do merge (`develop`, a menos que o projeto utilize outra base explícita).
2. Identifique os links/documentos enviados pelo usuário:
   - Link do Documento de **Análise** (Google Docs).
   - Link do Documento de **Evidência de Testes** (Google Docs).
   - Links ou números de **PRs Relacionados** (incluindo os gerados na etapa anterior).

---

### Passo 5: Leitura e Extração de Contexto
1. Acesse e leia o conteúdo dos links fornecidos (usando ferramentas como `read_url_content` com `/export?format=txt` se for Google Docs).
2. Inspecione o diff completo dos arquivos alterados no repositório:
   ```bash
   git diff <base>..<head>
   ```
3. Sintetize as informações para o template em texto direto:
   - **📌 Contexto Geral do Chamado:** Visão geral do chamado e do motivo principal da alteração, sintetizada com base nos documentos de Análise e Evidência de Testes. **Atenção:** Este bloco deve ser idêntico e se repetir em todos os PRs abertos para o mesmo chamado.
   - **🎯 Motivação e Contexto:** Explicação concisa da falha ou necessidade reportada no escopo específico do repositório/projeto atual.
   - **🛠️ Mudanças Realizadas:** Explicação técnica das rotinas, procedures, classes/units e regras modificadas.
   - **✨ Resultado:** Confirmação do comportamento pós-correção/implementação validado nos testes.

---

### Passo 6: Validação de Build do Projeto (`yarn build`)
1. Identifique o tipo de repositório alterado:
   - **Repositório de Banco de Dados (`banco`):** NÃO execute o build (avance diretamente para o passo seguinte).
   - **Demais Projetos (Delphi / Front-end / etc.):** Execute obrigatoriamente o build no diretório raiz do projeto afetado antes de prosseguir com a abertura do PR:
     ```powershell
     yarn build
     ```
2. Valide o retorno do comando:
   - Se o build falhar (erros de compilação ou sintaxe), **NÃO abra o Pull Request**. Interrompa o fluxo e relate os erros ao usuário para que sejam corrigidos antes da submissão.
   - Se o build for concluído com sucesso (código 0), avance para a validação do Git.

---

### Passo 7: Validação do Ambiente Git
Antes de disparar a criação do PR:
1. Navegue para o diretório do repositório correspondente e verifique se a branch local está sincronizada com a remota:
   ```bash
   git status
   ```
2. Se houver commits não enviados, envie para a branch remota (`git push origin <branch>`).
3. Verifique se o GitHub CLI está disponível e autenticado:
   ```bash
   gh auth status
   ```

---

### Passo 8: Criação do Pull Request como Draft
1. Salve o corpo do PR em um arquivo temporário no diretório de scratch (`<artifactDir>/scratch/pr_body.md`).
2. Execute o comando `gh pr create` passando como título **o nome exato da branch de origem**, corpo via `--body-file`, base, head e `--draft`:
   ```powershell
   gh pr create --draft --base "<branch_base>" --head "<branch_head>" --title "<branch_head>" --body-file "<caminho_para_pr_body.md>"
   ```
3. Capture a URL do PR gerado.

---

### Passo 9: Confirmação e Resposta ao Usuário
1. Apresente ao usuário:
   - O link do Pull Request criado no GitHub.
   - A prévia do corpo formatado com o template.
   - A confirmação de que o PR foi aberto no estado **Draft**.
   - Se houver múltiplos repositórios envolvidos (ex: cadeia lib ➔ consumidor ou banco + app), resuma o status de cada um e os PRs vinculados.

---

## Exemplos Práticos (Few-Shot)

### Exemplo 1: PR Único após Busca com `listar_branches.py`

**Entrada do Usuário:**
> Abra o PR para a branch `hotfix/(564.823)AJUSTE-EM-DATA-LIMITE-DE-COBRANCA-AO-MIGRAR-BENEFICIARIO`.
> Análise: `https://docs.google.com/document/d/doc-analise-123`
> Evidências: `https://docs.google.com/document/d/doc-evidencias-456`

**Ação Prévia Executada:**
```powershell
python "C:\Users\felipe\Downloads\listar_branches.py" --titulo "564.823"
```
*Resultado:* Encontrada no repositório `banco`, status `sem PR`.

**Comando de Abertura:**
```powershell
gh pr create --draft --base "develop" --head "hotfix/(564.823)AJUSTE-EM-DATA-LIMITE-DE-COBRANCA-AO-MIGRAR-BENEFICIARIO" --title "hotfix/(564.823)AJUSTE-EM-DATA-LIMITE-DE-COBRANCA-AO-MIGRAR-BENEFICIARIO" --body-file "scratch/pr_body.md"
```

---

### Exemplo 2: Cadeia de Pacotes (Biblioteca `api_notafiscal` ➔ Consumidor `hss`)

**Cenário:** O desenvolvedor alterou a `api_notafiscal`, usou `yarn link` para testar no `hss`, e agora vai abrir os PRs do chamado 566.418.

**Ação Prévia:**
1. `listar_branches.py --titulo "566.418"` encontra branches em `api_notafiscal` e `hss`.
2. `mapear_dependencias.py` confirma que `hss` consome `api_notafiscal`.

**Execução da Cadeia:**
1. **PR 1 (Biblioteca):**
   - Cria o PR na `api_notafiscal` como Draft (ex: `https://github.com/solussaude/api_notafiscal/pull/120`).
2. **Preparação do Consumidor (`hss`):**
   - Confirma que `hss/package.json` aponta para `https://github.com/solussaude/api_notafiscal#hotfix/(566.418)...`.
   - Executa `yarn install` e `yarn build` no `hss` para garantir que compila perfeitamente sem o `yarn link` local.
3. **PR 2 (Consumidor):**
   - Cria o PR no `hss` incluindo a URL da `api_notafiscal` em `## 🔄 PRs Relacionados`:
     ```markdown
     ---
     ## 🔄 PRs Relacionados
     * https://github.com/solussaude/api_notafiscal/pull/120
     ```

---

### Exemplo 3: Múltiplos Repositórios com Banco e Aplicação

**Entrada do Usuário:**
> Abra os PRs do chamado 565.000. Branch `hotfix/(565.000)correcao-migracao`.

**Abertura Sequencial:**
1. Cria PR em `banco` (#3958) sem build.
2. Valida build em `hss` (`yarn build`).
3. Cria PR em `hss` adicionando `https://github.com/solussaude/banco/pull/3958` na seção `## 🔄 PRs Relacionados`.
