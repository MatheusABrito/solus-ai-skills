---
name: analise-php-solus
description: >-
  Analisa objetos PHP (controllers, models, views, custom classes, scripts legados ou services) no repositório SolusWeb (solusweb_5_0, empresa, usuario, prestador, comum ou webservice) e gera um documento estruturado de arquitetura, recursos disponíveis e recomendação de reutilizar-vs-criar. Use esta skill sempre que o usuário pedir uma análise de código PHP/SolusWeb, quiser entender "para que serve" ou "como funciona" um controller/model/método/script, perguntar se pode reaproveitar algo existente antes de criar algo novo, pedir para mapear dependências ou acoplamento de um objeto PHP, ou estiver avaliando refatorar uma rotina SolusWeb. Também se aplica quando o usuário só cita o nome de um controller, model ou tela sem caminho completo — a skill inclui um passo de localização do arquivo.
---

# Análise de Objetos PHP - SolusWeb (Solus Saúde)

Esta skill define o padrão de análise estrutural de objetos, classes e scripts PHP no repositório **SolusWeb** (abrangendo a arquitetura MVC da `solusweb_5_0` e os módulos clássicos como `empresa/`, `usuario/`, `prestador/`, `comum/` e `webservice/`). O objetivo final é sempre o mesmo: dar ao desenvolvedor informação técnica precisa e confiável para decidir entre reutilizar código existente ou criar algo novo, mapeando com clareza o raio de impacto de qualquer alteração.

---

## Por que esse formato

Cada seção do documento existe para responder perguntas práticas que evitam retrabalho e decisões equivocadas de arquitetura:
- "O que esse script/controller faz e com o que ele conversa?" → Visão Geral e Arquitetura.
- "O que já existe pronto no ecossistema PHP que posso usar?" → Catálogo de Recursos.
- "Se eu mexer nessa query ou método, o que mais no portal quebra?" → Acoplamento Reverso.
- "Como funciona o algoritmo bancário/faturamento/regra interna?" → Análise de Métodos Críticos.
- "Eu crio um novo script/método ou reaproveito?" → Guia de Decisão.
- "Qual o padrão de segurança e código da SolusWeb?" → Boas Práticas e Padrões Solus Saúde.

---

## Ciclo de Vida do Artefato (Regra Mandatória)

Toda execução desta skill deve seguir estritamente o ciclo de vida de **Artifacts**:
1. **Criação do Artefato na Primeira Análise:**
   - Sempre gere um artefato Markdown no diretório oficial da sessão: `<appDataDir>\brain\<conversation-id>/analise_php_<nome_do_objeto>.md`.
   - Utilize a ferramenta de escrita com os metadados de artefato apropriados (`ArtifactMetadata`).
2. **Manutenção e Atualização Contínua no Mesmo Assunto:**
   - Se o usuário e o assistente continuarem discutindo o mesmo script/controller/model/assunto na conversa (ex: detalhamento de queries, validação de hipóteses, implementação de correção ou refatoração), **NUNCA gere respostas soltas fragmentadas no chat nem crie novos artefatos desnecessários**.
   - **Atualize o Artefato Existente** via edição de arquivo (`replace_file_content` ou regravação com `ArtifactMetadata`), enriquecendo as seções com as novas conclusões e código proposto. O artefato deve permanecer como a **fonte única e consolidada da verdade**.
3. **Apresentação no Chat:**
   - Não despeje a análise completa no chat.
   - Apresente no chat apenas a visão geral executiva, decisões de arquitetura e o link clicável absoluto `[Visualizar Análise Completa (Artifact)](file:///...)`.

---

## Estrutura Obrigatória do Documento de Análise

Sempre que esta skill for invocada, produza ou atualize o artefato Markdown estruturado rigorosamente com as seguintes seções:

### 0. Localização do Objeto (quando necessário)
Se o usuário citar apenas o nome do controller, model, tela ou rotina sem o caminho completo, localize o arquivo correspondente no repositório `solusweb` antes de iniciar:
* Se for arquitetura moderna (`solusweb_5_0`): verificar `app/controllers/`, `app/models/` ou `app/views/`.
* Se for módulo específico/legado: verificar na raiz dos módulos (`empresa/`, `usuario/`, `prestador/`, `comum/classes/`, `webservice/`).
* Caso haja duplicidade (ex: `listaBoletos.php` em `empresa/`, `usuario/` e view em `solusweb_5_0`), confirme explicitamente o alvo antes de prosseguir.

---

### 1. Visão Geral e Arquitetura do Arquivo / Classe
* **Finalidade do Objeto:** O que o arquivo ou classe resolve no ecossistema e qual seu domínio de negócio (ex: Faturamento, Emissão de Boletos, Autorizações, IRPF, Guias, Cadastro).
* **Camada Arquitetural e Padrão:** Identificar claramente se é:
  * **MVC `solusweb_5_0`:** Controller herdando de `App_Controller`, Model Active Record (com `where()`, `innerJoin()`, `find()`) ou View (`.html.php`).
  * **Módulo Clássico / Legado:** Script procedural de renderização direta, script com motor de templates (`Template`), ou classe utilitária em `comum/classes/` (ex: `Boleto.class.php`, `LayoutBoleto.class.php`).
* **Conexão e Interação com Banco de Dados:**
  * Como acessa o Oracle: via PDO centralizado (`DataBase::getInstance()`), ORM próprio da `solusweb_5_0`, ou classes utilitárias legadas (`new Query($bd)`, `new \Oracle()`).
  * Identificar se executa procedures/packages Oracle diretamente (ex: `PKG_FINANCEIRO`, `PKG_PAGA`).
* **Dependência de Sessão e Contexto:**
  * Quais variáveis de sessão globais são consumidas (`Session::getSistema()`, `Session::getIdUsuarioLogado()`, `$_SESSION["logando"]`, `$_SESSION["apelido_operadora"]`).
  * Como gerencia controle de acesso e permissões (ex: `Usuario::permissaoOutros`, `ConfiguracaoWeb::dados()`, `ConfiguracaoSistema::parametroString()`).

---

### 2. Catálogo de Recursos Disponíveis (Tabela)
Apresente uma tabela consolidada dos recursos (métodos públicos, actions de controller, queries estáticas em models ou funções utilitárias) expostos pelo arquivo.

A tabela deve conter:
* `Método / Ação`: Nome exato do método ou função.
* `Visibilidade / Tipo`: Visibilidade (`public`, `protected`, `private`) e tipo (`Action Controller`, `Model Scope/Query`, `Helper Function`, `Class Method`).
* `Descrição / Parâmetros`: Resumo da finalidade, parâmetros aceitos e retorno.
* `Link no Código`: Link clicável absoluto no formato `file:///` apontando diretamente para a linha de definição no arquivo PHP.

---

### 3. Acoplamento Reverso (Quem consome / depende deste arquivo)
Mapear quem chama este arquivo ou classe:
* **Rotas / Requisições Web:** Como esse método/arquivo é acionado pelo usuário ou pelo frontend (ex: URL base de rotas MVC, requisições AJAX em `.js`, formulários `action=""`).
* **Consumidores no Código:** Outros controllers, models ou scripts que instanciam a classe ou fazem `include`/`require`.
* Se o número de consumidores for extenso, sumarize por módulo (ex: "Consumido por 4 rotinas da Web Empresa e 2 do Totem"). Se for um endpoint isolado, declare explicitamente.

---

### 4. Análise Detalhada de Métodos Críticos
* Escolha os **2 ou 3 métodos de maior impacto**, complexidade de regras de negócio, integrações bancárias ou manipulação SQL.
* Explique a lógica interna: filtros condicionais, iterações, montagem de queries, tratamento de exceções (`try..catch (\PDOException $e)`) e formatação de saída.
* Utilize diagramas Mermaid quando houver fluxos com múltiplos desvios condicionais ou integrações externas (ex: Braspag, Itaú, safra, consulta de retorno bancário).

---

### 5. Guia de Decisão: Criar ou Reutilizar?
Ofereça um direcionamento técnico conclusivo:
1. **Reutilizar:** Indique exatamente quais métodos, classes (`comum/classes/`), models ou services existentes já cobrem a necessidade do desenvolvedor (evitando duplicar queries ou regras bancárias já homologadas).
2. **Criar Novo Recurso:** Caso seja necessário criar código novo:
   * Indicar a **camada correta** (ex: criar método no Model em vez de poluir o Controller; evitar a todo custo criar novos scripts procedurais soltos).
   * Seguir a arquitetura da `solusweb_5_0`, priorizando rotas e MVC sobre o legado clássico.

---

### 6. Boas Práticas e Padrões de Código Solus Saúde (PHP)
Padrões obrigatórios para qualquer desenvolvimento ou refatoração no repositório SolusWeb:
* **SQL 100% Parametrizado (Proibida Concatenação Direta):**
  * Toda consulta via PDO deve usar `prepare()` com `bindParam()` / `bindValue()`.
  * Em classes legadas `Query`, usar `addParam(":nome", $valor)`.
  * No ORM da `solusweb_5_0`, usar a notação com bind: `where(["campo = ? and outro = ?", $val1, $val2])`.
  * **Nunca** concatenar variáveis diretamente no SQL para evitar brechas de SQL Injection e erros de caracteres especiais.
* **Tratamento Defensivo de Variáveis:**
  * Uso correto de `isset()`, `empty()` e coalescência nula para evitar warnings/notices (`Undefined index` / `Trying to get property of non-object`).
* **Separação Rigorosa de Camadas:**
  * **Proibido colocar regras de negócio pesadas ou queries SQL diretamente nas Views (`.html.php` ou `.htm`).** As views devem apenas renderizar os dados preparados pelo Controller.
* **Preservar Formatação do Legado:**
  * Mexa estritamente nas linhas pertinentes à alteração. Não reformatar arquivos inteiros para manter limpos o histórico do Git e a revisão de PRs.

---

### 7. Engenharia Reversa de Saída (Outside-In Debugging)
Para rotinas que produzem artefatos bancários, fiscais ou relatórios (Boletos em PDF, Linha Digitável, Comprovantes de Pagamento, NFSe, Arquivos CSV/TXT de Faturamento):
* **Inspeção do Payload / Saída:** Verificar a linha digitável, código de barras gerado ou conteúdo do stream antes de deduzir falhas de dados.
* **Rastreabilidade de Regras Bancárias:** Conferir se a regra que bloqueia a visualização/impressão vem do banco de dados (tabelas `HSSLOPG`, `HSSRRETO`, `HSSRREME`), de parâmetros do sistema (`HSSPARAM`, `ConfiguracaoWeb`) ou de validação em classes comuns (`Boleto.class.php`).

---

### 8. Proposta de Correção / Refatoração (quando aplicável)
Sempre que a análise for motivada por um bug, incidente ou chamado:
* **Causa Raiz Identificada:** Diagnóstico direto e objetivo de onde e por que a falha ocorre.
* **Arquivos Impactados:** Lista completa com links clicáveis `file:///`.
* **Código Sugerido (Antes vs. Depois):** Trechos prontos de código demonstrando a alteração exata a ser aplicada.
* **Plano de Validação e Teste:** Roteiro prático para o desenvolvedor testar a correção no ambiente local/staging.

---

## Procedimento para Realizar a Análise

1. **Localizar o alvo** (verificar se é `solusweb_5_0`, `empresa`, `usuario` ou `comum`).
2. **Leitura e Mapeamento de Linhas:** Ler o arquivo PHP e anotar as linhas exatas de métodos e queries para construir os links `file:///`.
3. **Mapear Consumo e Dependências:** Rastrear quem chama o método ou de onde vêm os parâmetros de entrada.
4. **Verificar Parâmetros de Banco:** Identificar se a regra depende de flags em `HSSLOPG`, `HSSPARAM` ou `INTERCONFIG`.
5. **Estruturar o Documento:** Gerar a análise completa seguindo rigorosamente as seções acima.
6. **Entregar o Resultado:** Apresentar a análise ao usuário com direcionamentos claros para os próximos passos de implementação.
