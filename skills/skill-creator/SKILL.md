---
name: skill-creator
description: Use esta skill quando o usuário solicitar a criação, estruturação, refatoração, revisão ou teste de uma nova Skill para o agente. Conduz a entrevista de requisitos, define a estrutura de pastas, redige o SKILL.md com diretivas de alta aderência para LLMs e aplica checklists de validação.
---

# Criador de Skills (Skill Creator)

Guia operacional para projetar, estruturar, redigir e validar novas Skills com alta taxa de aderência para agentes no ecossistema Antigravity.

---

## 1. Entrevista de Alinhamento e Delimitação de Escopo

> [!IMPORTANT]
> **AÇÃO OBRIGATÓRIA DO AGENTE:** Ao receber o pedido para criar uma nova skill, **NÃO crie os arquivos imediatamente sem antes entrevistar o usuário** se os detalhes abaixo não estiverem totalmente claros. Apresente as perguntas de forma direta e objetiva:

1. **Objetivo Principal:** O que exatamente a nova skill deve capacitar o agente a fazer?
2. **Gatilhos de Acionamento:** Em quais situações, pedidos ou palavras-chave ela DEVE ser ativada? Em quais pedidos parecidos ela NÃO deve ser ativada?
3. **Comandos e Ferramentas:** Quais ferramentas, scripts, comandos CLI ou frameworks serão executados?
4. **Restrições e Proibições (Hard Constraints):** O que o agente está estritamente **proibido** de fazer durante a execução dessa skill?
5. **Critérios de Sucesso:** Como saberemos que o procedimento foi executado com sucesso (ex: testes passando, saída formatada, logs específicos)?
6. **Local de Armazenamento:** A skill será global (`~/.gemini/config/skills/<nome>/`) ou específica deste projeto (`.agents/skills/<nome>/`)?

*(Se o usuário já forneceu todas essas informações no prompt inicial, confirme o entendimento e avance para as próximas etapas).*

---

## 2. Estrutura de Diretórios Padrão

Toda skill deve seguir a organização modular abaixo:

```text
<nome-da-skill>/
├── SKILL.md              # Obrigatório: Ponto de entrada, frontmatter e instruções imperativas
├── references/           # Opcional: Manuais, regras de negócio, tabelas e docs carregados sob demanda
├── scripts/              # Opcional: Scripts automatizados determinísticos (PowerShell, Python, Bash)
├── examples/             # Opcional: Exemplos reais de prompts, entradas e saídas esperadas (Few-Shot)
└── resources/            # Opcional: Templates, esquemas JSON, dados estáticos ou fixtures
```

---

## 3. Estruturação e Redação do `SKILL.md` (Template Obrigatório)

Ao criar o arquivo `SKILL.md`, use a estrutura abaixo como base obrigatória:

```markdown
---
name: nome-da-skill
description: Use esta skill quando o usuário solicitar [ação específica]. Realiza [resumo do procedimento], garantindo [resultado esperado].
---

# Nome da Skill

[Breve resumo em 1 ou 2 parágrafos sobre o propósito da skill e valor entregue.]

---

## Regras Críticas e Restrições (Hard Constraints)

> [!IMPORTANT]
> - NUNCA faça [Ação proibida 1].
> - SEMPRE valide [Condição essencial] antes de [Ação].
> - NÃO prossiga se [Critério de parada].

---

## Procedimento Passo a Passo

### Passo 1: Preparação e Leitura de Referências
1. Identifique [Dados de entrada].
2. Se a tarefa envolver [Cenário específico], leia o manual complementar:
   * Consulte `[Guia Detalhado](references/manual.md)` com a ferramenta de leitura antes de continuar.

### Passo 2: Execução
1. Execute o script ou comando necessário:
   * Comando: `[comando]`
2. Valide o retorno esperado.

### Passo 3: Verificação e Validação
1. Inspecione o resultado final gerado.
2. Certifique-se de que atende aos critérios de aceite definidos.
```

---

## 4. Criação de Exemplos e Recursos Auxiliares

### 4.1. Exemplos (Few-Shot) em `examples/` ou no próprio `SKILL.md`
Modelos de IA aprendem e seguem padrões com muito mais precisão através de exemplos. Sempre forneça:
* **Entrada típica do usuário:** Exemplo do prompt real.
* **Ações executadas:** Quais comandos ou ferramentas o agente deve chamar.
* **Saída esperada:** Exemplo do código, diff ou resposta gerada.

### 4.2. Modularização com `references/`
* Mantenha o `SKILL.md` enxuto (foco no fluxo operacional).
* Mova tabelas de códigos de erro, especificações extensas de API ou regras de negócio para arquivos dentro de `references/`.
* No `SKILL.md`, insira links explícitos ordenando a leitura desses arquivos quando relevante.

---

## 5. Checklist Bloqueante de Validação (Gatekeeper)

Antes de entregar a skill como concluída para o usuário, o agente DEVE verificar:

- [ ] **Frontmatter Válido:** Possui delimitadores `---`, `name` em kebab-case e `description` rica em gatilhos em 3ª pessoa.
- [ ] **Gatilhos Claros:** A `description` deixa explícito **quando** a skill deve ser acionada.
- [ ] **Diretivas Imperativas:** O texto usa comandos diretos e evita sugestões passivas ou vagas.
- [ ] **Hard Constraints Claras:** O que é proibido está destacado com alertas (`> [!IMPORTANT]` ou `> [!WARNING]`).
- [ ] **Links Relativos Funcionais:** Todas as referências a `references/`, `scripts/` ou `examples/` usam links relativos em Markdown válidos.
- [ ] **Segurança e Privacidade:** Nenhum token, senha, dado confidencial ou caminho absoluto privado foi incluído.
- [ ] **Localização Correta:** Criada dentro de `~/.gemini/config/skills/<nome>/` ou `.agents/skills/<nome>/`.

---

## 6. Testes de Acionamento e Validação

Para garantir que a skill funciona, valide conceitualmente contra 3 cenários de teste:

1. **Teste 1 - Acionamento Direto (Gatilho Exato):**
   * Prompt: Pedido com as palavras-chave exatas da `description`.
   * Comportamento esperado: O agente deve identificar a skill na lista e abrir o `SKILL.md`.
2. **Teste 2 - Acionamento Indireto (Sinônimos / Caso Limite):**
   * Prompt: Pedido com intenção equivalente usando termos diferentes ou contexto incompleto.
   * Comportamento esperado: O agente deve reconhecer o objetivo e ativar a skill.
3. **Teste 3 - Falso Positivo (Caso Negativo):**
   * Prompt: Pedido correlato que NÃO deve acionar a skill.
   * Comportamento esperado: O agente não deve carregar a skill desnecessariamente.
