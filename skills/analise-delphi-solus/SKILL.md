---
name: analise-delphi-solus
description: >-
  Analisa objetos Delphi (units, classes, interfaces, records, métodos, forms ou data modules) no repositório do ERP Solus Saúde e gera um documento estruturado de arquitetura, recursos disponíveis e recomendação de reutilizar-vs-criar. Use esta skill sempre que o usuário pedir uma análise de código Delphi, quiser entender "para que serve" ou "como funciona" uma unit/classe/rotina, perguntar se pode reaproveitar algo existente antes de criar algo novo, pedir para mapear dependências ou acoplamento de um objeto Delphi, ou estiver avaliando refatorar uma rotina Object Pascal. Também se aplica quando o usuário só cita o nome de uma classe, form ou data module sem caminho completo — a skill inclui um passo de localização do arquivo.
---

# Análise de Objetos Delphi - ERP Solus Saúde

Esta skill define o padrão de análise estrutural de objetos e código Delphi (Object Pascal) no repositório Solus Saúde. O objetivo final é sempre o mesmo: dar ao usuário informação suficiente para decidir com segurança entre reutilizar código existente ou criar algo novo, entendendo o raio de impacto de qualquer mudança.

## Por que esse formato

Cada seção do documento existe para responder uma pergunta prática que normalmente leva o desenvolvedor a abrir 5 arquivos diferentes:
- "O que essa unit faz e com o que ela conversa?" → Visão Geral e Arquitetura
- "O que já existe pronto que eu poderia usar?" → Catálogo de Recursos
- "Se eu mexer aqui, o que quebra?" → Acoplamento Reverso (quem depende dela)
- "Como funciona a parte complicada?" → Análise de Métodos Críticos
- "Eu crio ou reaproveito?" → Guia de Decisão

Manter essa estrutura consistente entre análises é o que torna elas comparáveis e arquiváveis — não é burocracia, é o que permite ao usuário confiar no documento sem reler o código-fonte inteiro.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

Toda execução desta skill deve seguir estritamente o ciclo de vida de **Artifacts**:
1. **Criação do Artefato na Primeira Análise:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão: `<appDataDir>\brain\<conversation-id>/analise_delphi_<nome_da_unit_ou_classe>.md`.
   - Utilize a ferramenta de escrita com os metadados de artefato apropriados (`ArtifactMetadata`).
2. **Manutenção e Atualização Contínua no Mesmo Assunto:**
   - Se o usuário e o assistente continuarem discutindo a mesma unit/classe/rotina/assunto na conversa (ex: detalhamento de métodos, desenho de nova lógica, refatoração ou resolução de bugs), **NUNCA gere respostas soltas fragmentadas no chat nem crie novos artefatos desnecessários**.
   - **Atualize o Artefato Existente** via edição de arquivo (`replace_file_content` ou regravação com `ArtifactMetadata`), enriquecendo as seções com as novas conclusões e código proposto. O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Apresentação no Chat:**
   - Não despeje a análise completa no chat.
   - Apresente no chat apenas a visão geral executiva, decisões de arquitetura e o link clicável absoluto `[Visualizar Análise Completa (Artifact)](file:///...)`.

---

## Estrutura Obrigatória do Documento de Análise

Sempre que esta skill for invocada, produza ou atualize o artefato Markdown estruturado rigorosamente com as seguintes seções:

### 0. Localização do Objeto (quando necessário)
Se o usuário citar apenas o nome da classe/unit/form/rotina sem caminho, localize o(s) arquivo(s) candidatos no repositório antes de prosseguir. Se houver mais de um resultado plausível (ex: mesmo nome de classe em pastas diferentes, ou uma versão em `legacy/`), confirme com o usuário qual é o alvo antes de escrever a análise — evita gerar um documento sobre o arquivo errado.

### 1. Visão Geral e Arquitetura da Unit / Classe
*   **Finalidade do Objeto**: O que a Unit ou classe resolve no ecossistema e qual seu domínio de negócio ou camada arquitetural (ex: Controller, View, Model, Facade, DataModule, Legacy).
*   **Arquitetura, Herança e Acoplamento (saída)**: Quais classes ela herda, quais interfaces implementa, e quais dependências principais (seção `uses` da `interface` e `implementation`) ela possui. Identifique se ela consome APIs externas, faz chamadas HTTP (ex: com `RESTRequest4D.Solus`) ou interage diretamente com banco de dados (ex: `UDMDB` ou queries locais).
*   **Ciclo de Vida e Gerenciamento de Memória**: Como o ciclo de vida do objeto é gerenciado (instanciação manual via `Create`, injeção de dependência, singleton ou fábrica) e como garante a liberação segura de recursos (uso de `try..finally`, contagem de referência de interfaces, etc.).

### 2. Catálogo de Recursos Disponíveis (Tabela)
Apresente uma tabela consolidada dos recursos (classes, interfaces, records, construtores, procedures ou functions públicos/publicados) expostos pela Unit.
A tabela deve conter:
*   `Método / Recurso`: Nome exato do método, construtor, classe ou interface.
*   `Visibilidade / Tipo`: Visibilidade (Public, Published, Protected) e tipo (Procedure, Function, Constructor, Interface, Class).
*   `Descrição`: Resumo claro de sua finalidade, parâmetros principais e comportamento.
*   `Link no Código`: Link clicável absoluto no formato `file:///` apontando diretamente para a linha de definição ou início de implementação do método no arquivo `.pas`.

### 3. Acoplamento Reverso (quem depende desta Unit)
Este é o complemento da seção 1 e é o que torna a análise útil para decidir se é seguro alterar algo. Busque no repositório por outras units/forms/data modules que:
*   Importam esta unit no `uses`;
*   Instanciam suas classes ou chamam seus métodos públicos diretamente.

Apresente como uma lista curta (unit consumidora → o que ela usa daqui) e, se o número de consumidores for muito grande (mais de ~10), resuma por camada/módulo em vez de listar cada arquivo — o objetivo é dar uma ideia de raio de impacto, não uma lista exaustiva. Se nenhum consumidor for encontrado, diga isso explicitamente: é um sinal de que a unit é candidata a remoção ou está isolada, o que também é informação útil.

### 4. Análise Detalhada de Métodos Críticos
*   Escolha os 2 ou 3 métodos de maior impacto, complexidade algorítmica ou importância de negócio da Unit.
*   Explique a lógica interna do algoritmo (ex: iteração de listas, manipulação de JSON com `System.JSON`, tratamento de exceções com blocos `try..except`, queries SQL executadas).
*   Use diagramas Mermaid quando o fluxo tiver ramificações ou estados relevantes — pule o diagrama se o método for linear, ele só adiciona ruído nesse caso.

### 5. Guia de Decisão: Criar ou Reutilizar?
Ofereça um roteiro lógico para o usuário decidir entre:
1.  **Reutilizar**: Indique exatamente quais métodos, classes ou DataModules existentes já cobrem o requisito ou cenário dele. Use o que foi levantado nas seções 2 e 3 — a decisão deve se apoiar no que já foi mapeado, não em suposição nova.
2.  **Criar Novo Recurso**: Caso seja necessário criar nova lógica ou classe, indique a camada correta (ex: Controller, Model, View) e a pasta correta no repositório, respeitando a arquitetura do projeto e evitando pastas legadas (`legacy/`) sem necessidade real.

### 6. Boas Práticas e Padrões de Código Solus Saúde
Padrões operacionais e de codificação obrigatórios para quem for alterar, refatorar ou propor código Object Pascal no repositório Solus Saúde:
*   **Nomenclatura de Variáveis Locais (`L...`)**: Toda variável local declarada dentro de métodos deve obrigatoriamente começar com o prefixo `L` (ex: `LCpfCnpj`, `LRepositoryPessoa`, `LDataSet`, `LTotal`), diferenciando-se de parâmetros (`A...` ou `p...`) e atributos de classe (`F...`).
*   **Blocos Condicionais Obrigatórios (`begin / end`)**: Toda estrutura condicional (`if` e `else`) deve SEMPRE vir acompanhada de `begin` e `end`, mesmo quando contiver apenas uma linha de instrução. Nunca deixe `if` ou `else` soltos de linha única sem bloco delimitador.
*   **Consultas ao Banco com `Custom Select` (`IRepositoryCustom`)**: A criação de novas queries SQL pontuais deve seguir o padrão de repositório customizado via `TRepositoryCustom.New(DMDB.ADConnection1)` (unit `Connection.Repository.Custom`). Deve-se utilizar `AddCustomSelect`, `AddCustomCondition`, `AddCustomParam` e `FindAll` lendo via `DataSet`. Esse padrão elimina instanciação manual de `TFDQuery` com `Create/Free/finally` e garante segurança de memória via contagem de referências de interfaces.
*   **Preservar Formatação**: Reformatar código adjacente que não está sendo alterado polui o diff no Git e dificulta revisão e blame — mexa só no que precisa mudar.
*   **Separação de Camadas**: Lógica de negócio na View acopla a regra à interface gráfica, dificultando reuso e teste — mantenha a separação.
*   **Arquivos Legados**: Adicionar complexidade em pastas legadas aumenta a área que precisa ser migrada depois — só use se realmente não houver alternativa na arquitetura atual.

### 7. Engenharia Reversa de Saída (Outside-In Debugging)
Para rotinas que produzem **artefatos de saída** (XML de NF-Se/NFe/CT-e, JSON de APIs REST, Arquivos de Remessa CNAB de Boletos, arquivos PTU Unimed, SPED ou Relatórios/PDFs):
*   **Inspeção Obrigatória do Payload Bruto**: Ao investigar rejeições de webservices, erros de schema, dados faltantes no destino ou rejeições de parceiros (bancos, prefeituras, operadoras, front-end), a **primeira ação obrigatória** deve ser inspecionar o payload bruto gerado (o arquivo físico `.xml`, `.json`, `.rem` ou `.txt`). Nunca assuma que o dado não foi buscado no banco de dados apenas porque ele não apareceu no destino final.
*   **Isolamento de Camadas (Entrada vs. Serializador/Gerador)**: Se a propriedade em memória ou objeto foi devidamente alimentado na rotina de negócio, mas o artefato de saída continua sem o dado ou com formato divergente, a causa raiz está no **serializador/gerador** (ex: units de geração do ACBr como `pnfsNFSeW`/`pcnNFeW`, serializadores JSON como `DataSetSerialize`/`GBJSON`, units de bancos em `ACBrBanco*`, ou propriedades visuais de relatórios), e não na query de entrada.
*   **Transparência de Bibliotecas Internas (Forks do Ecossistema Solus)**: Componentes e bibliotecas compartilhadas (como `solussaude/acbr`, bibliotecas de conexão, repositórios custom) são forks e pacotes gerenciados internamente via git/yarn. Não os trate como "caixas pretas intocáveis": frequentemente eles contêm regras legadas, marretas históricas ou exceções por provedor/banco/layout (`if FProvedor <> ...` ou `if Banco = ...`) que suprimem ou transformam dados. A investigação deve se aprofundar no código-fonte dessas dependências sempre que houver divergência entre o objeto em memória e a saída gerada.

### 8. Proposta de Correção / Refatoração Sugerida (quando for análise de bug ou demanda)
Sempre que a análise envolver diagnóstico de erros, chamados corretivos ou refatoração:
*   **Causa Raiz Identificada:** Diagnóstico direto e objetivo de onde e por que a falha ocorreu (query de entrada, regra de negócio em memória ou serializador de saída).
*   **Arquivos Impactados:** Lista de units/forms/pacotes com caminhos e links clicáveis no padrão `file:///`.
*   **Código Sugerido (Antes vs. Depois):** Trechos prontos de código demonstrando a alteração exata a ser feita, respeitando rigorosamente os padrões Solus (prefixo `L`, `begin/end` em todos os ifs/elses, e `Custom Select` para queries).
*   **Plano de Validação e Teste:** Roteiro prático para o desenvolvedor reproduzir e validar a correção (como testar, inspeção do payload de saída, reenvio/consulta de lote).

---

## Procedimento para Realizar a Análise

1.  **Localizar o alvo** (seção 0 acima, se o caminho não foi dado).
2.  **Verificação de Saída em Integrações/Bugs**: Se a demanda envolver erro ou rejeição em geração de arquivos/integrações (XML, JSON, CNAB, PTU), valide primeiramente o payload gerado para identificar se a falha é na montagem da entrada ou no serializador do componente (seção 7).
3.  **Leitura do Código Fonte**: Leia a Unit Delphi completa (`.pas`) e, se for form ou data module, o `.dfm` associado. Para units muito grandes (legado extenso), leia primeiro a `interface` inteira (ela já mostra a superfície pública) e depois vá na `implementation` direto para os métodos identificados como críticos — não é necessário processar o arquivo inteiro linha a linha quando a interface já indica o que é relevante.
4.  **Mapear o acoplamento reverso**: busque referências à unit/classe em outros arquivos do repositório (seção 3).
5.  **Mapeamento de Linhas**: Identifique as linhas de início de definição e implementação dos métodos importantes para usar nos links `file:///`.
6.  **Elaborar a Solução**: Se for análise de erro ou refatoração, estruture a Causa Raiz e a Proposta de Correção com código pronto nos padrões Solus (seção 8).
7.  **Criação do Artefato**: Grave a análise na pasta de artefatos da conversa com nome descritivo (ex: `analise_unit_apianexo.md`).
8.  **Responda ao Usuário**: Indique a conclusão da análise, compartilhe o link do artefato gerado e faça perguntas de direcionamento para os próximos passos (ex: "quer que eu já aplique a correção na unit X?").
