---
name: abrir-pr
description: Use esta skill quando o usuário solicitar a criação ou abertura de um Pull Request (PR) no GitHub. O agente coleta as branches de origem e destino, analisa os documentos de contexto fornecidos (Análise e Evidência de Testes), valida a compilação via `yarn build` no projeto alterado (exceto banco), sintetiza motivação, mudanças e resultados no template padrão, anexa os links obrigatórios, define o título do PR identicamente ao nome da branch e abre o PR sempre como Draft via GitHub CLI (`gh pr create --draft`).
---

# Abertura de Pull Requests (PRs)

Skill especializada em preparar, formatar e abrir Pull Requests (PRs) no GitHub com alto padrão de clareza e rastreabilidade, utilizando os documentos de **Análise** e **Evidência de Testes** fornecidos pelo usuário para preencher com precisão técnica a motivação, alterações realizadas e resultados esperados, utilizando o **nome exato da branch de origem como título**, formatação direta em parágrafos com emojis nos cabeçalhos, e abrindo o PR **sempre como Draft**.

---

## Regras Críticas e Restrições (Hard Constraints)

> [!IMPORTANT]
> - **VALIDAÇÃO DE BUILD PRÉVIA (`yarn build`):** Sempre antes de efetuar a abertura do Pull Request, execute `yarn build` no diretório raiz do projeto que foi alterado para garantir que a compilação esteja 100% íntegra. **EXCEÇÃO:** Não execute o build quando as alterações forem exclusivamente no repositório de banco de dados (`banco`).
> - **TÍTULO DO PR DEVE SER O NOME DA BRANCH:** O título do Pull Request DEVE ser **SEMPRE o nome exato da branch de origem (head)** (ex: `hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL` ou `feature/(123.456)descricao-da-feature`). NUNCA altere, resuma ou formate o título com prefixos diferentes do nome da branch.
> - **SEMPRE ABRIR COMO DRAFT:** Todo Pull Request DEVE ser aberto obrigatoriamente no modo **Draft** (utilizando a flag `--draft` do `gh pr create`).
> - **ESTRUTURA DE TEXTO DIRETO:** As seções de `Motivação e Contexto`, `Mudanças Realizadas` e `Resultado` devem ser escritas diretamente em texto/parágrafos claros (sem formatação de blockquotes `>` ou itálico desnecessário).
> - **OBRIGATORIEDADE DOS LINKS DE CONTEXTO:** Os links para os documentos de **Análise** e **Evidência de Testes** fornecidos pelo usuário DEVEM ser anexados nos campos correspondentes da seção `## 🔗 Links Importantes` com os marcadores de ícone (`- 📄 **[Análise](URL)**` e `- 🧪 **[Evidência de testes](URL)**`). Se o usuário não fornecer algum dos links, solicite-os antes de criar o PR.
> - **SEÇÃO DE PRS RELACIONADOS CONDICIONAL:**
>   - Se houver PRs relacionados informados, liste-os na seção `## 🔄 PRs Relacionados`.
>   - Se **NÃO** houver PRs relacionados, a seção inteira `## 🔄 PRs Relacionados` e o seu divisor `---` DEVEM ser **completamente removidos** do corpo do PR.
> - **CONFERÊNCIA DE BRANCHES E COMMITS:** Nunca abra um PR sem antes validar qual é a branch de origem (head) e a branch de destino (base), e certificar-se de que todos os commits locais foram devidamente enviados ao repositório remoto (`git push`).

---

## Padrão de Emojis para Commits

Ao montar o commit, utilize os emojis padronizados do Gitmoji / Conventional Commits:

| Emoji | Prefixo | Significado / Uso |
|:---:|:---|:---|
| 🐛 | `:bug: fix:` | Correção de bug / problema |
| ✨ | `:sparkles: feat:` | Nova funcionalidade ou recurso |
| 📦 | `:package: build:` / `chore:` | Dependências, pacotes ou build |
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

### 🎯 Motivação e Contexto
<Contexto do problema ou necessidade de negócio extraído do documento de Análise>

### 🛠️ Mudanças Realizadas
<Resumo claro e técnico das alterações implementadas no código>

### ✨ Resultado
<Comportamento do sistema após a alteração, validado com base no documento de Evidência de Testes>

---

### 🔗 Links Importantes
- 📄 **[Análise](<URL_DO_DOCUMENTO_DE_ANALISE>)**
- 🧪 **[Evidência de testes](<URL_DO_DOCUMENTO_DE_EVIDENCIAS>)**

---

### 🔄 PRs Relacionados
* <URL_OU_NUMERO_DO_PR_RELACIONADO>
```

> [!NOTE]
> Lembre-se: caso não existam PRs relacionados, omita a seção `## 🔄 PRs Relacionados` e a linha divisória `---` anterior a ela.

---

## Procedimento Passo a Passo

### Passo 1: Coleta de Dados e Identificação de Branches
1. Identifique as branches envolvidas:
   - **Branch de Origem (Head):** Branch com as alterações desenvolvidas (ex: `hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL`). Se não informada, verifique a branch atual (`git branch --show-current`). **O nome desta branch será o título do PR.**
   - **Branch de Destino (Base):** Branch alvo do merge (ex: `develop`, `homolog`, `master`, ou branch pai informada).
2. Identifique os links/documentos enviados pelo usuário:
   - Link do Documento de **Análise** (ex: Google Docs).
   - Link do Documento de **Evidência de Testes** (ex: Google Docs).
   - Links ou números de **PRs Relacionados** (se houver).

### Passo 2: Leitura e Extração de Contexto
1. Acesse e leia o conteúdo dos links fornecidos (usando ferramentas como `read_url_content` se forem URLs acessíveis, exportando `/export?format=txt` se for Google Docs, ou utilizando o texto/arquivos informados pelo usuário).
2. Se necessário, inspecione o diff completo dos arquivos alterados:
   ```bash
   git diff <base>..<head>
   ```
3. Sintetize as informações para o template em texto direto:
   - **🎯 Motivação e Contexto:** Explicação concisa da falha ou necessidade reportada.
   - **🛠️ Mudanças Realizadas:** Explicação técnica das classes/units e regras modificadas.
   - **✨ Resultado:** Confirmação do comportamento pós-correção/implementação validado nos testes.

### Passo 3: Validação de Build do Projeto (`yarn build`)
1. Identifique o repositório/projeto onde as alterações foram realizadas:
   - **Exceção de Banco de Dados:** Se as alterações forem **exclusivamente no repositório de banco de dados (`banco`)**, não execute o build (avance diretamente para o passo seguinte).
   - **Demais Projetos (Delphi / Front-end / etc.):** Execute obrigatoriamente o build no diretório raiz do projeto afetado antes de prosseguir com a abertura do PR:
     ```powershell
     yarn build
     ```
2. Valide o retorno do comando:
   - Se o build falhar (erros de compilação ou sintaxe), **NÃO abra o Pull Request**. Interrompa o fluxo e relate os erros ao usuário para que sejam corrigidos antes da submissão.
   - Se o build for concluído com sucesso (código 0), avance para a validação do Git.

### Passo 4: Validação do Ambiente Git
Antes de disparar a criação do PR:
1. Verifique se a branch local está sincronizada com a remota:
   ```bash
   git status
   ```
2. Se houver commits não enviados, envie para a branch remota (`git push origin <branch>`).
3. Verifique se o GitHub CLI está disponível e autenticado:
   ```bash
   gh auth status
   ```

### Passo 5: Criação do Pull Request como Draft
1. Salve o corpo do PR em um arquivo temporário no diretório de scratch (`<artifactDir>/scratch/pr_body.md`).
2. Execute o comando `gh pr create` passando como título **o nome exato da branch de origem**, corpo via `--body-file`, base, head e `--draft`:
   ```powershell
   gh pr create --draft --base "<branch_base>" --head "<branch_head>" --title "<branch_head>" --body-file "<caminho_para_pr_body.md>"
   ```
3. Capture a URL do PR gerado.

### Passo 6: Confirmação e Resposta ao Usuário
1. Apresente ao usuário:
   - O link do Pull Request criado no GitHub.
   - A prévia do corpo formatado com o template.
   - A confirmação de que o PR foi aberto no estado **Draft**.

---

## Exemplos Práticos (Few-Shot)

### Exemplo 1: PR de Correção sem PRs Relacionados

**Entrada do Usuário:**
> Abra um PR da branch `hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL` para a `develop`.
> Análise: `https://docs.google.com/document/d/1cJuVV9j5mQRjb_8zBb4VV-7qRlBEJ-_qTtobzOughPI/edit`
> Evidências: `https://docs.google.com/document/d/1YzZkPeQcrBxFH4WPh4FGJk6lRIl2lliCbt-0pw-EDBU/edit`

**Corpo Gerado para o PR:**
```markdown
## 📝 Descrição

### 🎯 Motivação e Contexto
A operadora não conseguia transmitir a Nota Fiscal de Serviço Eletrônica (NFS-e) quando a razão social cadastrada continha o caractere especial '&'. Por ser um caractere reservado na especificação XML 1.0 adotada pelo Sistema Nacional da NFS-e, o envio direto causava erro de validação e rejeição por XML malformado no portal nacional.

### 🛠️ Mudanças Realizadas
Implementamos o tratamento e escapamento do caractere especial na rotina de envio (`RegistraNfse.Model.Integra.TecnoSpeed.Nacional.Send.pas`), convertendo '&' para '&amp;' na geração do conteúdo XML e ajustando a validação de caracteres inválidos para aceitar a entidade devidamente tratada.

### ✨ Resultado
Após a aplicação da correção, o XML da NFS-e passa a ser gerado com o devido escapamento ('&amp;'), permitindo a transmissão com sucesso no Portal Nacional e mantendo a integridade da razão social original.

---

## 🔗 Links Importantes
- 📄 **[Análise](https://docs.google.com/document/d/1cJuVV9j5mQRjb_8zBb4VV-7qRlBEJ-_qTtobzOughPI/edit)**
- 🧪 **[Evidência de testes](https://docs.google.com/document/d/1YzZkPeQcrBxFH4WPh4FGJk6lRIl2lliCbt-0pw-EDBU/edit)**
```

**Comando Executado:**
```powershell
gh pr create --draft --base "develop" --head "hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL" --title "hotfix/(565.526)TRATAMENTO-DE-RAZAO-SOCIAL-AO-ENVIAR-CARACTERE-ESPECIAL" --body-file "scratch/pr_body.md"
```

---

### Exemplo 2: PR com PRs Relacionados

**Entrada do Usuário:**
> Crie o PR da branch `feature/(800.456)novo-campo-faturamento` para a `develop`.
> Análise: `https://docs.google.com/document/d/doc-analise-123`
> Evidências: `https://docs.google.com/document/d/doc-evidencias-456`
> PR Relacionado: `https://github.com/solussaude/solusweb/pull/1950`

**Corpo Gerado para o PR:**
```markdown
## 📝 Descrição

### 🎯 Motivação e Contexto
Identificamos que o sistema estava apresentando uma falha durante a validação de cartões da bandeira MasterCard.

### 🛠️ Mudanças Realizadas
Para corrigir esse comportamento, realizamos um ajuste na rotina para que ela passe a abranger todas as faixas de numeração utilizadas pela bandeira.

### ✨ Resultado
Após aplicarmos a correção, o sistema voltou a responder como esperado.

---

## 🔗 Links Importantes
- 📄 **[Análise](https://docs.google.com/document/d/doc-analise-123)**
- 🧪 **[Evidência de testes](https://docs.google.com/document/d/doc-evidencias-456)**

---

## 🔄 PRs Relacionados
* https://github.com/solussaude/solusweb/pull/1950
```

**Comando Executado:**
```powershell
gh pr create --draft --base "develop" --head "feature/(800.456)novo-campo-faturamento" --title "feature/(800.456)novo-campo-faturamento" --body-file "scratch/pr_body.md"
```
