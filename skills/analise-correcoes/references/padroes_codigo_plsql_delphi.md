# Padrões de Código: PL/SQL (Oracle) e Delphi (Solus)

Diretrizes obrigatórias para propostas de código híbridas (Diff + Bloco Completo) em soluções de banco e aplicação.

---

## 1. Padrão PL/SQL (Oracle — Projeto de Banco Solus)

Todo código SQL sugerido nos planos de correção deve seguir rigorosamente a sintaxe e as convenções do projeto de banco em PL/SQL da Solus:

### Convenções de Nomenclatura e Variáveis
- **Parâmetros de Entrada/Saída:** Prefixados com `p_` (ex: `p_id_importacao`, `p_cpf`, `p_status`).
- **Variáveis Locais:** Prefixadas com `v_` (ex: `v_nnumeusua`, `v_nome_beneficiario`, `v_qtd_registros`).
- **Constantes:** Prefixadas com `c_` em maiúsculas (ex: `c_situacao_ativa CONSTANT VARCHAR2(1) := 'A';`).
- **Cursores Locais:** Prefixados com `cur_` ou `c_` (ex: `cur_beneficiarios`).

### Tipagem e Integridade
- **Uso Obrigatório de `%TYPE` e `%ROWTYPE`:** Nunca declare tamanhos literais de colunas existentes (ex: use `v_cpf hssusua.c_cpfusua%TYPE;` em vez de `v_cpf VARCHAR2(11);`).
- **Tratamento de Exceções:** 
  - Trate explicitamente exceções comuns (`NO_DATA_FOUND`, `TOO_MANY_ROWS`, `DUP_VAL_ON_INDEX`).
  - Se a ausência de registro for uma condição de negócio normal, capture `NO_DATA_FOUND` e trate de forma controlada (`v_encontrado := FALSE;`).
- **Sanitização e Conversão:**
  - Utilizar as funções corporativas de banco (ex: `somente_numeros(p_dado)`, `nvl(p_campo, 'valor')`).
  - Tratar limites com `ROWNUM = 1` ao buscar existência pontual para evitar erros `TOO_MANY_ROWS` desnecessários.
- **Sintaxe de JOINs Tradicional Oracle (Nunca ANSI JOIN):**
  - O projeto de banco e as queries do ERP utilizam estritamente a sintaxe nativa Oracle tradicional (`FROM tabela_a a, tabela_b b WHERE a.campo = b.campo` e `a.campo = b.campo(+)` para outer joins).
  - **NUNCA utilize sintaxe ANSI** (`JOIN ... ON ...`, `INNER JOIN`, `LEFT JOIN`).
- **Formato Obrigatório de Scripts Diagnósticos e Consultas:**
  - Todo script SQL fornecido para diagnóstico deve ser escrito no formato **PL/SQL Oracle** (blocos anônimos `DECLARE ... BEGIN ... END;` com `DBMS_OUTPUT.PUT_LINE` para relatórios de triagem ou queries SQL nativas Oracle com bind variables).
  - **Verificação Obrigatória de Tabelas Reais:** É proibido supor ou inferir nomes de tabelas genéricos (ex: `CADBENE`, `ESTTXTPADRAO`). Toda tabela deve ser verificada previamente nos DataModules (`.dfm`), units ou packages do repositório (ex: `HSSUSUA` para beneficiários, `SEGUSUA` para operadores/logins, `HSSPEMAI` para textos padrão de e-mail, `HSSSAIDA` para caixa de saída).
- **Transacionalidade:**
  - Não incluir `COMMIT` ou `ROLLBACK` soltos dentro de procedures de packages utilitárias. O controle transacional deve ser orquestrado na camada de serviço ou procedure de controle.

### Exemplo de Estrutura Padrão PL/SQL
```sql
PROCEDURE valida_beneficiario_ativo (
  p_cpf            IN  hssusua.c_cpfusua%TYPE,
  p_contrato_origem IN  hssusua.nnumetitu%TYPE,
  p_valido         OUT VARCHAR2,
  p_msg_erro       OUT VARCHAR2
) IS
  v_codi_usua  hssusua.ccodiusua%TYPE;
  v_nome_usua  hssusua.cnomeusua%TYPE;
  v_num_titu   hssusua.nnumetitu%TYPE;
BEGIN
  p_valido   := 'S';
  p_msg_erro := NULL;

  IF p_cpf IS NULL OR TRIM(p_cpf) = '' THEN
    RETURN;
  END IF;

  BEGIN
    SELECT u.ccodiusua,
           u.cnomeusua,
           u.nnumetitu
      INTO v_codi_usua,
           v_nome_usua,
           v_num_titu
      FROM hssusua u
     WHERE somente_numeros(u.c_cpfusua) = somente_numeros(p_cpf)
       AND u.csituusua = 'A'
       AND ROWNUM = 1;

    -- Beneficiário ativo localizado na base
    p_valido   := 'N';
    p_msg_erro := 'CPF já cadastrado para o beneficiário ativo: ' || 
                  v_codi_usua || ' - ' || v_nome_usua || 
                  ' (Contrato: ' || TO_CHAR(v_num_titu) || ').';
  EXCEPTION
    WHEN NO_DATA_FOUND THEN
      p_valido := 'S';
  END;
END valida_beneficiario_ativo;
```

---

## 2. Padrão Delphi (HSS)

- **Espelhar o Fonte (todas as linguagens):** antes de propor código, leia o método e os vizinhos e copie o estilo do arquivo: declaração de variáveis (bloco `var`, ordem, prefixos como `L`/`v_`/`p_`), nomes de variáveis, métodos e funções, formato da lógica (`begin/end`, `if/else`, `case`), indentação, espaçamento, caixa e idioma. Não introduza padrão novo, mesmo que mais moderno.
- **Menor Alteração Cabível:** a correção deve ser a mais adequada à causa comprovada e a menor possível: ajuste a condição, lista ou linha existente em vez de criar método, parâmetro ou camada. Não refatore nem mexa em código fora do ponto da falha.
- **Diff Mínimo e Cirúrgico:** Não reformatar o código legado existente. Mantenha os espaçamentos e estilos do arquivo original para evitar conflitos de merge e poluição de histórico no Git.
- **Encoding e Quebra de Linha:** Arquivos `.pas`, `.dfm` e `.dpr` devem manter **UTF-8 com BOM** e quebras de linha **CRLF**.
- **Gerenciamento de Memória:** Todo objeto criado (`TFDQuery`, `TStringList`, `TFDStoredProc`) deve ser protegido por `try..finally` e liberado com `Free` ou `FreeAndNil`.
- **Parametrização Segura:** Nunca concatenar variáveis diretamente em strings SQL; sempre utilizar parâmetros (`ParamByName('nome').AsString := valor`).
