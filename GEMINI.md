# Memória e Diretrizes Globais do Usuário

## 1. Identificação de Chamados e Títulos de Conversa (Opção A)

- **Prioridade de Identificação:** Sempre que o usuário iniciar uma conversa para investigar, diagnosticar ou propor correções em chamados e demandas (especialmente utilizando as skills `analise-correcoes` ou `analise-demanda-solus`), a identificação pelo número do chamado é mandatória.
- **Titulação Automática do Histórico (Opção A):** O Antigravity define o nome da conversa na barra lateral (*Conversations*) com base no texto da **1ª mensagem**. O usuário iniciará a conversa incluindo o número do chamado logo na primeira mensagem (ex: `Chamado 123456: [anexo/descrição]`).
- **Comportamento do Assistente:**
  1. **Destaque no Cabeçalho:** A primeira resposta do agente DEVE começar destacando o identificador: `# Chamado [número] - [Título Resumido]`.
  2. **Artefatos e Planos:** Todos os artefatos gerados (`implementation_plan.md`, relatórios de análise, etc.) devem conter o número do chamado em seu título e cabeçalho.
  3. **Lembrete Amigável se Faltar:** Caso a primeira mensagem do usuário não tenha incluído o número do chamado, o agente deve extrair o número do documento/laudo analisado e adicionar uma dica no início da resposta:
     `> [!TIP] Para facilitar a localização posterior no histórico, você pode renomear esta conversa no menu lateral para **Chamado [número] - [Assunto]**.`

