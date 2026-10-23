# Testes Efetivos, Revisão Crítica e Aprendizado Ativo

Diretrizes para desenhar planos de teste que comprovem a correção, executar a revisão crítica da proposta e fixar o conhecimento gerado.

---

## 1. Estrutura de Testes que Demonstram a Correção

Planos de teste não devem ser listas genéricas de cliques ("abrir tela, clicar em salvar e ver se dá erro"). Cada caso deve responder a uma pergunta técnica precisa:

| Categoria | Pergunta a Responder | Critério de Aceite |
| :--- | :--- | :--- |
| **Cenário Original** | O caso reproduz a falha antes da alteração? O que muda exatamente depois? | Antes: falha (comportamento observado). Depois: sucesso (comportamento esperado comprovado com dados). |
| **Comportamento Preservado** | Os fluxos e contratos que já funcionavam continuam entregando o mesmo resultado? | Cenários adjacentes legítimos continuam sendo aceitos sem regressão. |
| **Limites Pertinentes** | O que acontece em valores nulos, duplicidade, permissões, volume ou concorrência? | Resposta controlada e segura para entradas de borda. |
| **Teste Discriminante** | Qual resultado mostraria que a nossa hipótese de causa raiz estava errada? | Um caso negativo que comprova que a causa raiz tratada é a verdadeira. |

> [!NOTE]
> Para requisitos de desempenho, evite termos vagos como "responder instantaneamente". Especifique a métrica esperada (ex: "tempo de resposta < 2 segundos com 5.000 registros") ou registre a lacuna caso a métrica não tenha sido acordada.

---

## 2. Revisão Crítica Pré-Entrega (Crítica Reversa)

Antes de concluir a proposta de correção, o analista deve submeter a solução à seguinte pergunta:

> **"Em qual cenário realista essa alteração NÃO resolve o chamado ou PREJUDICA um comportamento existente?"**

### Checklist da Revisão:
1. **Consumidores Afetados:** Quem mais consome a procedure, método ou tabela alterada? Há outras telas ou jobs chamando a mesma rotina?
2. **Consistência Híbrida (Diff × Bloco Completo):** O diff explicativo e o bloco de código completo representam exatamente a mesma alteração?
3. **Classificação de Achados:**
   - **Bloqueador:** Risco real de regressão ou corrupção de dados (deve ser corrigido na proposta antes de entregar).
   - **Pendência de Validação:** Ponto que depende de confirmação de regra de negócio com a equipe.
   - **Melhoria Futura / Opcional:** Sugestão de refatoração ou estilo que não deve travar a correção cirúrgica do bug.

---

## 3. Aprendizado Ativo e Fixação de Conceitos

Toda entrega da skill deve conter ao final quatro elementos educativos para o desenvolvedor:

1. **Conceito Central:** O princípio arquitetural ou de engenharia envolvido no caso (ex: integridade de entidades fracas, isolamento transacional, concorrência otimista), explicado de forma clara e acessível.
2. **Sinal para Reconhecer Novamente:** Padrão de código ou sintoma em chamados futuros que indicará o mesmo tipo de vulnerabilidade.
3. **Limite da Solução:** Um cenário realista em que aplicar essa mesma abordagem seria inadequado ou contraproducente.
4. **Pergunta de Aplicação (Prática de Recuperação):** Uma pergunta de raciocínio desafiando o desenvolvedor a prever o comportamento do sistema sob outra condição (com gabarito oculto ou separado).

---

## 4. Ficha Técnica Reutilizável (Pós-Validação)

Quando um diagnóstico e correção forem homologados pela equipe, uma ficha curta pode ser arquivada:
```markdown
- **Sintoma:** [Descrição objetiva do erro reportado]
- **Condições de Ocorrência:** [Configurações e parâmetros específicos]
- **Causa Confirmada:** [Explicação direta do ponto de falha]
- **Evidências:** [Arquivo, método, query ou trace de log]
- **Correção Validada:** [Abordagem aplicada e aprovada]
- **Versão:** [Branch / release da homologação]
- **Teste de Não-Recorrência:** [Caso de teste que detecta regressão]
- **Onde NÃO Aplicar:** [Limites de contexto]
```
