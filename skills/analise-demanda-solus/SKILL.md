---
name: analise-demanda-solus
description: >-
  Analisa, diagnostica e valida demandas e chamados no ecossistema Solus Saúde, tanto a partir de chamados brutos (e-mails, PDFs de entendimento, tickets com busca de causa raiz em 6 superfícies) quanto confrontando Documento de Entendimento vs. Laudo do Analista Dev. Cria e mantém atualizado o artefato de análise no Antigravity, provando a causa raiz no código/banco com links diretos e gerando o roteiro prático para o desenvolvedor.
---

# Análise e Validação de Demandas - Solus Saúde

Esta skill define o padrão para analisar, auditar e diagnosticar demandas, chamados e especificações técnicas no ciclo de vida de desenvolvimento da Solus Saúde, contemplando dois cenários:
1. **Demanda com Laudo Dev (Auditoria de Especificação):** Confronta o *Documento de Entendimento* (alinhamento com o cliente) contra o *Documento de Análise / Laudo Técnico* (direcionamento do analista dev), fazendo a prova real no código para proteger o desenvolvedor de inconsistências, omissões ou gambiarras.
2. **Demanda Bruta / Chamado sem Laudo (Diagnóstico Técnico de Causa Raiz):** Recebe o entendimento bruto, chamado, e-mail ou relato do cliente e realiza o diagnóstico transversal da causa raiz provada no código e banco.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

Toda execução desta skill deve seguir estritamente o ciclo de vida de **Artifacts**:
1. **Criação do Artefato na Primeira Análise:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão: `<appDataDir>\brain\<conversation-id>/analise_demanda_<numero_ou_tema>.md`.
   - Utilize a ferramenta de escrita com os metadados de artefato apropriados (`ArtifactMetadata`).
2. **Manutenção e Atualização Contínua no Mesmo Assunto:**
   - Se o usuário e o assistente continuarem discutindo a mesma demanda/chamado/assunto na conversa (ex: usuário respondeu às perguntas de bloqueio, forneceu novo anexo/dado de reprodução, solicitou aprofundar uma rotina ou detalhar o código sugerido), **NUNCA gere respostas soltas fragmentadas nem crie novos artefatos desnecessários**.
   - **Atualize o Artefato Existente** via edição de arquivo (`replace_file_content` ou regravação com `ArtifactMetadata`), enriquecendo as seções com as novas conclusões, eliminando lacunas e marcando premissas validadas. O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Apresentação no Chat:**
   - Não despeje o conteúdo completo da análise no chat.
   - Apresente no chat apenas o **Resumo Executivo** (status da análise: Aprovada, Aprovada com Ressalvas ou Bloqueada), os **Bloqueios / Perguntas Críticas** que exigem ação do usuário/analista, e o link clicável absoluto `[Visualizar Análise Completa (Artifact)](file:///...)`.
4. **Identificação do Número do Chamado:**
   - Destaque obrigatoriamente o número do chamado no título da primeira resposta (`# Chamado [número] - [Resumo]`) e no cabeçalho do artefato gerado.
   - Caso a mensagem inicial do usuário não contenha o número do chamado (gerando título genérico no histórico da IDE), extraia o número do documento/laudo e inclua um lembrete no início da resposta sugerindo a renomeação da conversa no menu lateral.

---

## Passo 0 - LGPD e Mascaramento de Dados

Antes de registrar dados na análise ou no chat:
- [MUST] Identificadores pessoais reais (CPF, CNS, RG, carteirinha, nomes de pacientes) devem ser mascarados com marcadores consistentes: `<CPF_1>`, `<CNS_1>`, `<BENEFICIARIO_1>`.
- Caso um número específico de contrato ou guia seja indispensável para reprodução da query, cite-o uma única vez na seção de Reprodução e não espalhe pelo documento.

---

## Passo 1 - Portão de Perguntas (Perguntar Antes de Varrer)

Antes de iniciar varreduras extensas no repositório, avalie se há dados suficientes. Uma pergunta no início economiza horas de busca no módulo errado:

| Sinal no Chamado | Situação | Ação Obrigatória |
|---|---|---|
| **Alvo indefinido** | Não se sabe o menu, tela, relatório ou portal (Web, Desktop Delphi, React, Mobile). | Pare e pergunte qual o caminho/menu exato percorrido pelo usuário. |
| **Sem reprodução** | Não há exemplo concreto (número de guia, contrato, competência, protocolo). | Solicite um exemplo real para rastrear os dados. |
| **Regra não registrada** | O comportamento esperado não possui base legal (ANS, TISS) nem regra contratual clara. | Pergunte de onde vem a regra esperada antes de assumir como bug. |
| **Escopo aberto** | Pedidos genéricos como "ajustar em todos os pontos onde usa isso". | Pergunte se o escopo pode ser delimitado às telas prioritárias. |

> Se algum sinal estiver presente, formule de **2 a 4 perguntas diretas e fechadas**, explicitando o motivo de cada pergunta (qual caminho de busca ela elimina). Registre as respostas na seção de premissas do artefato.

---

## Passo 2 - Varredura Transversal das 6 Superfícies

No ecossistema Solus Saúde, regras e parâmetros quase nunca residem em uma camada isolada. Inspecione e documente os achados nas 6 superfícies:

1. **Desktop Delphi:** `comum/src/` (units compartilhadas), `<modulo>/src/legacy/`, `hss/`, `contas/`, `crm/`.
   - *Atenção:* Buscar literais E acessores indiretos (ex: parâmetros de sistema lidos em propriedades como `DMDB.fornecedorBiometriaFacial`).
2. **Portal Web PHP (SolusWeb):** `solusweb/` (`comum/classes/`, `empresa/`, `usuario/`, `prestador/`), `solusweb_5_0/`.
3. **Portais React:** Projetos frontend React (`src/pages/`, `src/**/api/resources/`), Design System `solussaude-ui`.
4. **Banco de Dados Oracle:** `banco/scriptgenerico/packages/`, `banco/campos/`, `banco/dominio/`, `banco/parametros/`.
   - Validar se tabelas, colunas, views e packages citados existem de fato.
5. **APIs e Microsserviços:** APIs Horse em Delphi (`api_*`) e Spring Boot em Java (`japi_*`).
6. **App Beneficiário / Integrações:** Payloads de webservices e integrações externas (TISS, autorizadores, biometria).

*Nota:* Se uma superfície não for impactada, declare explicitamente *"Sem impacto identificado: rotina X não é consumida por esta camada"*. O silêncio não é aceito.

---

## Passo 3 - Prova da Causa Raiz (Correções) ou Alvo da Mudança (Evoluções)

- **Em Correções (Bugs):** A análise só é conclusiva se enunciar:
  > *"O comportamento indesejado X ocorre porque, em `<repo>/<arquivo>:<linha>`, o trecho `<código>` executa `<ação>` quando `<condição>`."*
  - Toda causa raiz deve trazer o link `file:///` e o trecho exato de código. Sem trecho, deve ser rotulada como **Hipótese** acompanhada do que falta para confirmação.
  - Separe expressamente **Causa** de **Sintoma** (ex: valor errado na tela é sintoma; cálculo com arredondamento incorreto na package é a causa).
- **Em Evoluções (Novos Recursos):** Mapeie o alvo exato onde a regra deve nascer, verificando se o módulo de destino não está fechado para novos desenvolvimentos e mapeando precedentes existentes no produto.

---

## Estrutura Obrigatória do Documento de Análise (Artefato)

O artefato Markdown gerado deve conter rigorosamente as seguintes seções:

### 1. Resumo Executivo e Classificação
* **Classificação:** Correção de Defeito ou Evolução / Novo Requisito.
* **Objetivo Real do Cliente:** Em 2 a 4 linhas, o problema prático sem jargões.
* **Contexto de Negócio e Módulo:** Faturamento, Prestador, Beneficiário, Comercial, etc.
* **Status da Análise:** `[Aprovada para Dev]` | `[Aprovada com Ressalvas]` | `[Bloqueada por Inconsistência / Falta de Dados]`.

### 2. Matriz de Confronto (quando houver Laudo do Analista Dev)
*Apenas para Cenário 1 (Entendimento vs Análise):*
* **Alinhados e Coerentes:** Requisitos do cliente contemplados na análise técnica.
* **Lacunas / Omissões:** Pedidos do cliente ignorados pelo analista.
* **Divergências / Distorções:** Pontos onde o analista propôs lógica diferente ou restritiva.
* **Suposições Não Validadas / Gambiarras:** Soluções paliativas sugeridas (ex: sequencial por `HHMMSS`, queries sem bind).

### 3. Prova da Causa Raiz / Alvo da Mudança
* **Localização Exata:** Link clicável no formato `file:///` para arquivo e linha.
* **Trecho de Código Comprovado:** Trecho citado do fonte.
* **Mecanismo da Falha:** Explicação lógica detalhada do porquê o código atual falha.
* **Causa vs. Sintoma:** Distinção explícita.

### 4. Varredura das 6 Superfícies e Raio de Impacto
Tabela consolidando os achados em cada camada (Desktop Delphi, Portal Web PHP, React, Banco Oracle, APIs, App/Integrações).
* **Consumidores Compartilhados:** Quem mais passa pela rotina alterada e qual o risco de regressão.

### 5. Roteiro Prático para o Desenvolvedor
1. **Passo 1 (Banco de Dados / Estrutura):** Migrações, novos campos, packages.
2. **Passo 2 (Regra de Negócio / Backend):** Services, controllers, procedures.
3. **Passo 3 (Interface / Apresentação):** Telas, forms, components.
4. **Passo 4 (Cenário de Teste / Massa):** Como simular e validar o caso corrigido.

### 6. Lacunas, Hipóteses e Bloqueios
* **Premissas Validadas:** Respostas trazidas pelo operador.
* **Pendências / Bloqueios:** Lista pronta de perguntas curtas que o desenvolvedor pode copiar e enviar ao analista ou cliente antes de codificar.
