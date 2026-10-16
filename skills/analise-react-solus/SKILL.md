---
name: analise-web-beneficiario
description: >-
  Analisa objetos TypeScript/React (componentes, custom hooks, services de API, stores do Redux, rotas, contextos ou páginas) no repositório web_beneficiario e gera um documento estruturado de arquitetura, recursos disponíveis, camada correta de implementação (front vs. back) e recomendação de reutilizar-vs-criar. Use esta skill sempre que o usuário pedir uma análise de código frontend, quiser entender "para que serve" ou "como funciona" um componente/hook/service, perguntar se pode reaproveitar algo existente antes de criar algo novo, pedir para mapear dependências ou acoplamento de um objeto React/TypeScript, estiver avaliando refatorar uma rotina frontend, ou estiver decidindo onde implementar uma regra de negócio, validação ou cálculo (front ou back). Também se aplica quando o usuário só cita o nome de um componente, hook ou service sem caminho completo — a skill inclui um passo de localização do arquivo.
---

# Análise de Objetos TypeScript/React - Portal Web Beneficiário

Esta skill define o padrão de análise estrutural de objetos, componentes e código TypeScript/React no repositório `web_beneficiario`. O objetivo final é sempre o mesmo: dar ao usuário informação suficiente para decidir com segurança entre reutilizar código existente, criar algo novo no front, ou perceber que a implementação certa está no backend.

## Por que esse formato

Cada seção do documento existe para responder uma pergunta prática:
- "O que esse componente/hook faz e com o que ele conversa?" → Visão Geral e Arquitetura
- "O que já existe pronto que eu poderia usar?" → Catálogo de Recursos
- "Se eu mexer aqui, o que quebra?" → Acoplamento Reverso (quem consome)
- "Isso devia mesmo estar no front?" → Camada Correta (Front vs. Back)
- "Como funciona a parte complicada?" → Análise de Elementos Críticos
- "Eu crio ou reaproveito?" → Guia de Decisão

---

## Ciclo de Vida do Artefato (Regra Mandatória)

Toda execução desta skill deve seguir estritamente o ciclo de vida de **Artifacts**:
1. **Criação do Artefato na Primeira Análise:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão: `<appDataDir>\brain\<conversation-id>/analise_react_<nome_do_componente_ou_hook>.md`.
   - Utilize a ferramenta de escrita com os metadados de artefato apropriados (`ArtifactMetadata`).
2. **Manutenção e Atualização Contínua no Mesmo Assunto:**
   - Se o usuário e o assistente continuarem discutindo o mesmo componente/hook/service/assunto na conversa (ex: divisão de componentes, migração para React Query, refatoração de estado Redux ou correções), **NUNCA gere respostas soltas fragmentadas no chat nem crie novos artefatos desnecessários**.
   - **Atualize o Artefato Existente** via edição de arquivo (`replace_file_content` ou regravação com `ArtifactMetadata`), enriquecendo as seções com as novas conclusões e código proposto. O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Apresentação no Chat:**
   - Não despeje a análise completa no chat.
   - Apresente no chat apenas a visão geral executiva, decisão front vs. back e o link clicável absoluto `[Visualizar Análise Completa (Artifact)](file:///...)`.

---

## Estrutura Obrigatória do Documento de Análise

Sempre que esta skill for invocada, produza ou atualize o artefato Markdown estruturado rigorosamente com as seguintes seções:

### 0. Localização do Objeto (quando necessário)
Se o usuário citar apenas o nome do componente/hook/service sem caminho, localize o(s) arquivo(s) candidatos no repositório antes de prosseguir. Se houver mais de um resultado plausível, confirme com o usuário qual é o alvo antes de escrever a análise.

### 1. Visão Geral e Arquitetura do Componente / Hook / Módulo
*   **Finalidade do Recurso**: O que o componente, hook customizado, service, context ou store resolve no ecossistema e qual seu domínio de negócio ou caso de uso (ex: Page, Componente de UI Reutilizável, Provider de Contexto, Custom Hook, Store Slice Redux, Hook do React Query).
*   **Arquitetura, Dependências e Acoplamento (saída)**: Quais dependências principais (imports ES6) ele possui. Identifique se ele consome recursos de API externa em `src/services/api/resources`, se faz uso de queries/mutations do `@tanstack/react-query`, ou se despacha actions e consome dados do estado global com seletores do Redux (`@reduxjs/toolkit`).
*   **Gerenciamento de Estado e Ciclo de Vida**: Como gerencia o estado (local via `useState`, formulário via `react-hook-form` + `yup`, cache via React Query, global via Redux/Redux Persist). Como lida com efeitos colaterais e ciclo de vida (blocos `useEffect`, tratamento de loaders, subscrições ou escuta de eventos).

### 2. Catálogo de Recursos Disponíveis (Tabela)
Apresente uma tabela consolidada dos recursos (interfaces, types, componentes, hooks customizados, seletores, actions, funções utilitárias ou métodos de serviço) expostos pelo arquivo/módulo.
A tabela deve conter:
*   `Recurso / Função`: Nome exato do componente, hook, função, interface ou action.
*   `Tipo / Exportação`: Tipo do recurso (ex: Component, Custom Hook, Helper Function, Type/Interface, Redux Selector/Action, Query/Mutation) e tipo de exportação (`default export` ou `named export`).
*   `Propriedades / Parâmetros`: Principais props aceitas (para componentes/providers) ou argumentos de entrada e tipo de retorno (para hooks/helpers).
*   `Link no Código`: Link clicável absoluto no formato `file:///` apontando diretamente para a linha de definição ou início de implementação do recurso no arquivo fonte TS/TSX.

### 3. Acoplamento Reverso (quem consome este recurso)
Busque no repositório outros componentes, páginas ou hooks que importam e usam o recurso analisado. Apresente como lista curta (consumidor → o que ele usa daqui). Se houver muitos consumidores (mais de ~10), resuma por área/página em vez de listar tudo — o objetivo é dar a real ideia do raio de impacto de uma mudança. Se não houver consumidores, diga isso explicitamente (candidato a remoção ou recurso isolado).

### 4. Camada Correta: Front ou Back?
Esta seção existe porque nem toda lógica encontrada (ou solicitada pelo usuário) pertence ao frontend. Antes de recomendar implementação no front, avalie:
*   **Validação e regra de negócio**: se a lógica decide algo que afeta dados persistidos, valores financeiros, elegibilidade de benefício ou qualquer regra que não pode depender só do que o cliente envia, ela deve existir (ou já existir) no backend — o front pode replicar para UX, mas não pode ser a única camada de verdade.
*   **Cálculos sensíveis**: cálculos que envolvam valores monetários, mensalidades, ou regras que mudam com frequência (tabelas, contratos) tendem a já ter — ou merecer — uma implementação no ERP/back (Delphi/PL-SQL), evitando duplicar a regra em dois lugares que podem divergir.
*   **Já existe endpoint para isso?**: verifique em `src/services/api/resources` se já existe um recurso de API que cobre a necessidade antes de assumir que precisa ser calculado/decidido no front.
*   Quando identificar que a melhor implementação é no back, diga isso claramente na análise e indique o que muda no front (só consumir o resultado) — não decida sozinho a favor do front só porque é o repositório em análise.

### 5. Análise Detalhada de Elementos Críticos
*   Escolha os 2 ou 3 componentes, hooks ou funções de maior impacto, lógica ou complexidade de negócio no arquivo analisado.
*   Explique a lógica interna do código:
    - Efeitos colaterais (`useEffect`) e dependências do hook.
    - Otimizações de renderização (uso de `useMemo`, `useCallback`, `React.memo`).
    - Lógica de tratamento de erros na requisição, estados de loading, success, e error.
    - Regras de validação associadas (esquemas do `Yup`).
*   Use diagramas Mermaid quando o fluxo tiver ramificações ou estados relevantes — pule o diagrama se o fluxo for linear.

### 6. Guia de Decisão: Criar ou Reutilizar?
Ofereça um roteiro lógico para o usuário decidir entre:
1.  **Reutilizar**: Indique se já existem componentes de UI no `@solussaude-ui/react` ou na pasta `src/components`, custom hooks na pasta `src/hooks`, ou services que resolvam a demanda do usuário. Apoie-se no que foi levantado nas seções 2 e 3.
2.  **Criar Novo Recurso no Front**: Caso seja necessário implementar nova lógica *e* a seção 4 confirmar que ela pertence ao front, indique a camada e pasta corretas:
    - Componente visual e agnóstico -> `src/components` (estilizado com `styled-components`).
    - Páginas e fluxos específicos -> `src/pages` correspondente.
    - Lógica compartilhada / hooks de estado complexo -> `src/hooks`.
    - Integração de endpoints HTTP -> `src/services/api/resources` correspondente, tipando requests e responses.
    - Estado global complexo ou persistido -> `src/store` utilizando Redux Toolkit.
3.  **Encaminhar para o Back**: Se a seção 4 apontou que a lógica pertence ao backend, deixe isso explícito como recomendação principal, mesmo que implique uma segunda análise (na skill de Delphi) antes de prosseguir no front.

### 7. Boas Práticas e Regras do Repositório
Padrões operacionais do repositório `web_beneficiario` — e o motivo de cada um:
*   **Preservar Formatação**: Respeitar ESLint (`eslint.config.js`) e Prettier (`.prettierrc.json`); reformatar código não modificado polui o diff e dificulta revisão.
*   **Prevenção de Vazamento de Memória**: Funções de limpeza em `useEffect` (`clearTimeout`, `clearInterval`, `removeEventListener`, cancelamento de subscrições) evitam que efeitos continuem rodando após o componente desmontar.
*   **Tipagem Estrita**: Evitar `any` mantém os erros de contrato de dados visíveis em tempo de compilação em vez de estourar em produção.
*   **Otimização de Renderização**: Dependências desnecessárias ou ausentes em hooks causam loops de re-renderização — vale checar isso especificamente nos elementos críticos da seção 5.

---

## Procedimento para Realizar a Análise

1.  **Localizar o alvo** (seção 0 acima, se o caminho não foi dado).
2.  **Leitura do Código Fonte**: Leia os arquivos de componentes (`.tsx`), hooks/services/stores (`.ts`) e estilos associados.
3.  **Mapear o acoplamento reverso**: busque outros arquivos que importam o recurso analisado (seção 3).
4.  **Avaliar a camada correta**: antes de fechar a recomendação, cheque se a lógica em questão pertence ao back (seção 4) — isso pode mudar toda a recomendação final.
5.  **Mapeamento de Linhas**: Identifique as linhas de início de definição e exportação dos recursos para usar nos links.
6.  **Criação do Artefato**: Grave a análise na pasta de artefatos da conversa com nome descritivo (ex: `analise_componente_xxxx.md`).
7.  **Responda ao Usuário**: Indique a conclusão da análise, compartilhe o link do artefato gerado e faça perguntas de direcionamento para os próximos passos.
