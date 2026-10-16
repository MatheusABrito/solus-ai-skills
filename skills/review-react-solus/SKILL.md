---
name: review-react-solus
description: 'Revisão de código React e TypeScript nos portais da Solus Saúde (web_beneficiario, design system @solussaude-ui). Verifica regras de negócio na camada correta (front vs back), gerenciamento de estado Redux Toolkit, TanStack Query, re-renders, tipagem TypeScript, PII em logs e reuso de componentes de UI. Suporta PRs mistos com APIs backend.'
when_to_use: 'Use ao revisar diff, PR, pull request, branch ou arquivos React/TypeScript (.ts, .tsx, .js, .jsx) de portais frontend da Solus Saúde ("revisa esse PR react", "code review react", "olha esse componente", "pode mergear no front?"). Se o PR contiver alterações em APIs backend associadas, esta skill também analisa a integração de ponta a ponta.'
---

# Revisão de Código - React / TypeScript (Solus Saúde)

## Propósito e Escopo

Revisar alterações em arquivos `.tsx`, `.ts`, `.jsx` e `.js` dos portais frontend da Solus Saúde (como `web_beneficiario` e portais de autoatendimento baseados em React).
O frontend lida com a experiência do paciente e do beneficiário: interfaces quebradas, vazamento de PII em logs de console ou regras financeiras isoladas no front geram vulnerabilidades graves de segurança e inconsistências operacionais.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

1. **Criação do Artefato na Primeira Revisão:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão:
     `<appDataDir>\brain\<conversation-id>/review_react_<identificador_pr_ou_componente>.md`
   - Forneça `ArtifactMetadata` (`UserFacing: true`, `Summary: ...`).
2. **Atualização Contínua no Mesmo Assunto:**
   - Se o desenvolvedor ajustar o componente ou continuarmos discutindo melhorias, refatorações de hooks ou correções de estado neste mesmo PR, **atualize o mesmo artefato** (`replace_file_content` ou regravação com `ArtifactMetadata`).
   - O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Comunicação no Chat:**
   - No chat, apresente a abertura ("O que ficou bom"), o **Veredito** (Aprovado, Aprovado com Ressalvas ou Requer Alterações), o total de Bloqueadores e o link clicável direto para o Artifact.

---

## Suporte a PRs Mistos (Frontend + APIs Backend)

Se o PR ou chamado envolver alterações no frontend e nas APIs consumidoras (Java Spring Boot ou Delphi Horse):
- [MUST] Verifique a coerência dos contratos DTO:
  - Os nomes dos campos serializados no JSON batem com as interfaces TypeScript?
  - Novas rotas no backend possuem correspondência nos services de `src/services/api/resources`?
- Consolide os achados em um único laudo integrado.

---

## Checklist de Revisão por Severidade

### Bloco 1 - Bloqueadores (Impedem o Merge)

#### 1.1 Regra de Negócio na Camada Errada (Front vs. Back)
- **Cálculos Críticos Apenas no Front:** Regras de elegibilidade de beneficiário, carências, cálculo de valores financeiros de coparticipação ou mensalidades calculadas exclusivamente no cliente: **Bloqueio**.
  - O frontend pode simular para melhorar a UX, mas o backend (API/Oracle) DEVE ser a fonte única da verdade e validar os valores antes de persistir.

#### 1.2 Segurança e LGPD
- **PII em Logs de Console:** Uso de `console.log`, `console.warn` ou `console.error` imprimindo objetos com dados pessoais (CPF, nome, carteirinha, diagnósticos, resultados de exames): **Bloqueio**.
- **Segredos em Variáveis Públicas:** Chaves de API privadas, tokens de administração ou credenciais em variáveis com prefixo público (`REACT_APP_*` ou `VITE_*`).

#### 1.3 Estado e Tipagem Estrita
- **Mutação Direta de Estado Redux:** Mutação direta de propriedades do estado fora dos reducers do Redux Toolkit (`createSlice`).
- **TypeScript Abusivo com `any`:** Uso indiscriminado de `any` para mascarar erros de tipagem em contratos de API ou props essenciais de componentes.

---

### Bloco 2 - Importante (Robustez, Ciclo de Vida e Performance)

- **Tratamento de Estados no TanStack Query:** Hooks `useQuery` ou `useMutation` sem tratamento explícito dos estados de carregamento (`isLoading`) e falha (`isError`), resultando em travamentos de interface ou tela em branco (*white screen of death*).
- **Loops em `useEffect`:** Efeitos colaterais (`useEffect`) com arrays de dependências incorretos gerando requisições contínuas em laço infinito contra a API.
- **Reuso do Design System `@solussaude-ui`:** Criação de componentes visuais básicos do zero (botões, inputs, caixas de diálogo, modais) quando já existem equivalentes homologados no pacote `@solussaude-ui/react`.
- **Re-renders Excessivos:** Funções ou objetos inline complexos passados diretamente para componentes filhos pesados ou listas longas sem uso de `useCallback` / `useMemo`.

---

### Bloco 3 - Sugestões e Melhorias Oportunistas

- **Sugestões:** Padronização de nomenclatura de custom hooks (`use...`), desestruturação limpa de props, remoção de imports não utilizados.
- **Melhorias Oportunistas (Pré-existentes):** Refatorar código antigo para componentes funcionais e hooks caso a rotina tocada utilize classes legadas. **Nunca bloqueia o PR**.

---

## Formato Padrão do Laudo de Revisão (Artefato)

```markdown
# Laudo de Revisão de Código - React / TypeScript

**Alvo:** <Branch / PR / Componente .tsx>
**Data:** <Data da análise>
**Veredito:** [Aprovado] | [Aprovado com Ressalvas] | [Requer Alterações]

## 1. O que ficou bom
- Componente.tsx:linha - Ponto positivo real confirmado no código.

## 2. Achados de Revisão (Ordenados por Severidade)

### [Bloqueador] Componente.tsx:123 - Resumo do problema
* **Por quê:** Consequência concreta (ex: cálculo financeiro sem validação no back, PII vazando no console).
* **Correção Recomendada:**
```tsx
// Trecho de código TypeScript/React corrigido
```
* **Texto sugerido para o comentário do GitHub:**
```markdown
`Componente.tsx:123`: <Explicação em 2 a 4 linhas no imperativo, pronta para colar no PR>
```

## 3. Integração com APIs Backend
(Se houver alteração de contrato de API, mapear coerência aqui)

## 4. Fechamento e Próximos Passos
- Veredito final justificado.
```
