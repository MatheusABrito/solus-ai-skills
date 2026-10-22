# Exemplos Práticos de Uso (Few-Shot)

Este documento contém exemplos de interações reais entre analistas e a IA para servir de guia de comportamento e resposta esperada.

---

## Exemplo 1: Pedido Direto com Caminho Completo

### Prompt do Analista
> "Preciso rodar um yarn build do repositório C:\Users\Joao\Documents\GitHub\api_beneficiario para gerar uma beta de teste. Pode rodar por favor?"

### Sequência de Ações Executadas pela IA

1. **Inspecionar integridade de alterações locais:**
   ```powershell
   git -C "C:\Users\Joao\Documents\GitHub\api_beneficiario" status --short
   ```
   *Retorno:*
   ```text
    M src/controller/Beneficiario.Controller.Protocolo.pas
    M src/model/Beneficiario.Model.PKGBeneficiario.Protocolo.pas
   ```
   *Conclusão:* Existem 2 arquivos com alterações em andamento. Eles **NUNCA** devem ser resetados.

2. **Aplicar ou verificar o patch de encoding:**
   ```powershell
   py "C:\Users\Joao\.gemini\config\skills\build-delphi-solus\scripts\patch_wide_linux.py" "C:\Users\Joao\Documents\GitHub\api_beneficiario"
   ```
   *Retorno:*
   ```text
   Sucesso: Patch aplicado com sucesso em C:\Users\Joao\Documents\GitHub\api_beneficiario\node_modules\workflows\src\APIs\wide_linux.py
   ```

3. **Disparar o yarn build:**
   ```powershell
   yarn --cwd "C:\Users\Joao\Documents\GitHub\api_beneficiario" build
   ```

4. **Validar a saída da compilação e integridade:**
   - Conferir se o log contém `API_BENEFICIARIO :: Compilado com sucesso`.
   - Conferir se não há nenhuma linha de `Erro ao converter o arquivo, valide o encoding`.
   - Executar novamente `git status --short` para confirmar que as alterações locais continuam intactas.

### Resposta Entregue pela IA

> O build do repositório `api_beneficiario` foi concluído com sucesso e a versão beta foi gerada!
>
> - **Patch de encoding:** Aplicado preventivamente no script `wide_linux.py`.
> - **Erros de decodificação:** Zero erros durante as etapas `Convert do fonte` e `Revert do fonte`.
> - **Compilação:** `API_BENEFICIARIO :: Compilado com sucesso` em 106s.
> - **Preservação de código:** Suas alterações em `Beneficiario.Controller.Protocolo.pas` e `Beneficiario.Model.PKGBeneficiario.Protocolo.pas` continuam 100% preservadas e intactas no repositório.

---

## Exemplo 2: Relato de Erro de Encoding

### Prompt do Analista
> "Fui rodar yarn build na api_comercial e começou a aparecer um monte de 'Erro ao converter o arquivo, valide o encoding'. Pode consertar e compilar?"

### Sequência de Ações Executadas pela IA

1. Identificar o caminho do repositório (`C:\Users\Joao\Documents\GitHub\api_comercial`).
2. Executar `patch_wide_linux.py "C:\Users\Joao\Documents\GitHub\api_comercial"`.
3. Executar `yarn --cwd "C:\Users\Joao\Documents\GitHub\api_comercial" build`.
4. Confirmar que o erro foi sanado e o binário compilado.
