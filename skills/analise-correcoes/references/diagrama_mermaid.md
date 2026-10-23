# Diretrizes de Diagramação com Mermaid (Caminho Crítico e Alto Contraste)

Orientações para construir diagramas Mermaid (`graph TD` ou `sequenceDiagram`) legíveis, robustos e focados no problema investigado.

---

## 1. Foco no Caminho Crítico Relevante

- **Mapear Apenas o Relevante:** O diagrama deve focar estritamente no caminho percorrido pelo fluxo do chamado. Não inclua dependências externas, `node_modules` ou serviços a menos que façam parte efetiva da cadeia de falha ou da solução proposta.
- **Destaque de Transformação de Dados:** Destaque visualmente o nó ou etapa onde o dado assume um valor inválido ou onde uma condição de negócio deixa de ser verificada.
- **Legenda de Certeza:**
  - Nós com borda sólida: Trechos verificados estaticamente no código.
  - Nós com borda tracejada (`stroke-dasharray: 5 5`): Trechos inferidos ou dependentes de validação de runtime.

---

## 2. Padrão Visual de Alto Contraste (Dark e Light Mode)

Para garantir legibilidade nítida em qualquer tema do IDE, as classes de estilo devem obrigatoriamente definir `color` com tons escuros:

```mermaid
%% Definição de estilos com alto contraste garantido
classDef userAction fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0f172a;
classDef unitFile fill:#f3e8ff,stroke:#9333ea,stroke-width:2px,color:#3b0764;
classDef methodCall fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d;
classDef failurePoint fill:#fee2e2,stroke:#dc2626,stroke-width:2.5px,stroke-dasharray: 5 5,color:#7f1d1d;
classDef dbLayer fill:#ccfbf1,stroke:#0d9488,stroke-width:2px,color:#134e4a;
```

---

## 3. Regras de Sintaxe Anti-Quebra

Para assegurar que o parser do Mermaid nunca falhe:
1. **NUNCA** use ponto-e-vírgula (`;`) dentro de rótulos de nós `["..."]` ou textos de conexões `|...|`.
2. **NUNCA** use operadores de seta (`->`, `-->`, `-.->`) dentro de rótulos de nós.
3. **NUNCA** use aspas aninhadas (`"`, `'`) ou colchetes extras (`[`, `]`) dentro de rótulos.
4. Identificadores de nós devem ser alfanuméricos limpos (ex: `AcaoUsuario`, `ValidacaoCpf`, `ProcInsere`).
5. Termos com símbolos devem ser descritos em texto (ex: escreva `e comercial` em vez de `&`).
