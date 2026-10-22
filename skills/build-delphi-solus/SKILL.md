---
name: build-delphi-solus
description: 'Executa yarn build e compilação em repositórios de APIs Delphi da Solus Saúde (api_beneficiario, api_comercial, api_financeiro, api_ptu, etc.), com tratamento preventivo de encoding no wide_linux.py da biblioteca workflows e preservação obrigatória das alterações locais.'
when_to_use: 'Use sempre que o usuário solicitar a compilação ou execução de yarn build em repositórios de APIs Delphi (api_beneficiario, api_comercial, api_financeiro, api_ptu, api_admbeneficiario), para geração de versão beta de teste, ou ao relatar o erro "Erro ao converter o arquivo, valide o encoding".'
---

# Build de APIs Delphi Solus (yarn build com Suporte Multi-Encoding)

Skill especializada em executar com segurança e previsibilidade o processo de `yarn build` em repositórios de APIs Delphi da Solus Saúde. Ela soluciona preventivamente incompatibilidades de decodificação no script `wide_linux.py` (responsável pelo pré-processamento de tipos para compilação Linux) e assegura que todo o trabalho em andamento (work-in-progress) desenvolvido pelo analista permaneça estritamente intacto para testes de versão beta.

Para entender os detalhes técnicos de como o Windows, o Python e o Delphi interagem com os formatos de encoding (UTF-8 com BOM e CP1252), consulte o guia técnico em [references/encoding_wide_linux.md](references/encoding_wide_linux.md).

---

## Regras Críticas e Restrições (Hard Constraints)

> [!CAUTION]
> - **PRESERVAÇÃO OBRIGATÓRIA DO CÓDIGO DO ANALISTA:** NUNCA execute `git checkout`, `git restore`, `git reset`, `git clean` ou qualquer comando destrutivo. O analista altera os fontes exatamente para compilar uma versão beta contendo suas mudanças. Qualquer perda de código em desenvolvimento é inaceitável.
> - **ISOLAMENTO DO PATCH:** O patch de compatibilidade deve modificar **única e exclusivamente** o script `node_modules/workflows/src/APIs/wide_linux.py`. É terminantemente proibido editar ou alterar arquivos da pasta `src/` ou regras de negócio para forçar compilação.
> - **NÃO INTERROMPER O CICLO DO MSBUILD:** O comando `yarn build` aciona internamente o MSBuild com o compilador Delphi, podendo levar entre 1 e 3 minutos. Trate a execução de forma assíncrona/background e aguarde a notificação de término sem realizar polling contínuo em loop.

---

## Procedimento Passo a Passo

### Passo 1: Preparação e Leitura de Referências
1. **Identificar o Repositório Alvo:**
   - Obtenha o nome ou caminho absoluto da API informada pelo usuário (ex: `C:\Users\Joao\Documents\GitHub\api_beneficiario`).
   - Se o usuário informar apenas o nome da API, localize-a no diretório padrão de repositórios do usuário.
2. **Consultar Casos de Uso:**
   - Antes de iniciar, consulte os fluxos de diálogo e saídas esperadas em [examples/build_workflow_example.md](examples/build_workflow_example.md).
3. **Registrar o Estado Local das Alterações:**
   - Execute uma checagem rápida no repositório para inspecionar os arquivos atualmente modificados pelo desenvolvedor:
     ```powershell
     git -C "<caminho_do_repositorio>" status --short
     ```
   - Guarde essa lista mentalmente para confirmar no final que nenhuma alteração foi perdida ou desfeita.

### Passo 2: Execução
1. **Aplicar o Patch de Suporte Multi-Encoding:**
   - Execute o script determinístico [scripts/patch_wide_linux.py](scripts/patch_wide_linux.py) passando o caminho da API:
     ```powershell
     py "$env:USERPROFILE\.gemini\config\skills\build-delphi-solus\scripts\patch_wide_linux.py" "<caminho_do_repositorio>"
     ```
   - O script é idempotente: se o patch já tiver sido aplicado anteriormente, ele valida e não faz alterações redundantes.
2. **Disparar a Compilação (`yarn build`):**
   - Execute o build utilizando a flag `--cwd` para garantir o diretório de execução correto:
     ```powershell
     yarn --cwd "<caminho_do_repositorio>" build
     ```
   - Como se trata de um processo demorado de compilação C++/Delphi/MSBuild, aguarde o término do comando de forma reativa.

### Passo 3: Verificação e Validação
1. **Validar Logs de Pré-processamento e Compilação:**
   - Certifique-se de que as fases `Convert do fonte...` e `Revert do fonte...` foram finalizadas **sem nenhuma ocorrência** da mensagem `"Erro ao converter o arquivo, valide o encoding"`.
   - Confirme a presença da mensagem de sucesso final: `<NOME_DA_API> :: Compilado com sucesso`.
2. **Garantir a Integridade do Código do Analista:**
   - Execute novamente:
     ```powershell
     git -C "<caminho_do_repositorio>" status --short
     ```
   - O retorno deve ser idêntico ao estado registrado no Passo 1, comprovando que nenhum arquivo do analista foi revertido.
3. **Reportar ao Analista:**
   - Informe que o build foi concluído com sucesso, o tempo de execução, a ausência de erros de encoding e a confirmação de que suas alterações locais estão 100% preservadas para o teste da versão beta.

---

## Checklist Bloqueante de Validação

Antes de concluir qualquer atendimento com esta skill, valide:

- [ ] O repositório foi validado e possui `package.json` e `node_modules/workflows`.
- [ ] As alterações locais do analista foram inspecionadas e não foram descartadas (`git status --short`).
- [ ] O script `patch_wide_linux.py` foi executado com sucesso.
- [ ] O `yarn build` concluiu com código de saída 0.
- [ ] Nenhuma mensagem de erro de encoding ocorreu no log.
- [ ] A mensagem `Compilado com sucesso` foi emitida pelo script da Solus.
- [ ] O estado das alterações do analista permaneceu intacto após o término.