# Triagem Mínima e Investigação Orientada por Hipóteses

Baseado nos princípios de Effective Troubleshooting do Google SRE, esta diretriz substitui a varredura indiscriminada de código por uma investigação focada em hipóteses concorrentes e dados.

---

## 1. Ficha Curta de Triagem (Passo 1)

Antes de iniciar buscas no repositório, extraia dos materiais disponíveis:

```markdown
- **Comportamento Esperado:** [O que o sistema deveria fazer segundo a regra]
- **Comportamento Observado:** [O que o sistema fez ou erro exibido]
- **Cenário Mínimo de Reprodução:** [Dados exatos: parâmetros, telas, contrato, CPF, etc.]
- **Ambiente e Versão:** [Base teste/produção, versão do executável/commit informado]
- **Alcance / Impacto:** [Atinge um único cliente, uma rotina específica ou o sistema inteiro?]
- **Mudanças Recentes:** [Houve deploy recente, migração de banco ou alteração correlata?]
```

> [!TIP]
> Preencha a ficha com o material já fornecido (docs, laudos, chamados). Questione o usuário **apenas** quando a informação faltante for indispensável para diferenciar duas causas plausíveis.

---

## 2. Investigação por Hipóteses Concorrentes

1. **Trate a Pré-investigação como Hipótese, não Conclusão:** Se o laudo técnico sugerir "o erro é na procedure X", valide contra o código. Se o código mostrar que X funciona ou nem é executada nesse fluxo, aponte a divergência explicitamente com evidências.
2. **Acompanhe os Dados e suas Transformações:** Não rastreie apenas a cadeia de chamadas de métodos. Rastreie como o dado entra, como ele é filtrado, onde ele assume um valor incorreto ou nulo e onde a condição lógica se perde.
3. **Pare a Expansão Cega:** Se 2 ou 3 buscas no código não trouxerem evidências adicionais:
   - Interrompa a navegação aleatória.
   - Liste as hipóteses plausíveis remanescentes.
   - Formule a próxima pergunta/busca que melhor discrimine as hipóteses.
   - Se ainda faltar dado (ex: parâmetros de runtime, versão de package remota), registre a pendência claramente.
4. **Separação entre Urgência e Risco:**
   - **Urgência alta:** Encurta o tempo e a extensão da apresentação inicial (foco na Camada 1: Decisão Rápida).
   - **Risco:** Define o rigor técnico de validação e revisão de impacto. **Urgência NUNCA reduz o rigor de segurança da análise.**
