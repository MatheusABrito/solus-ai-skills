---
name: teste-integracao-solus
description: Cria, revisa, depura e estende testes de integração Java do repositório testesintegracao da Solus Saúde, especificamente no módulo comercial. Use para solicitações relacionadas aos pacotes comercial.banco, comercial.entidade e comercial.tests, à classe SuiteComercial, à preparação ou restauração de massa de dados, à análise local de PRs e às falhas de compilação ou execução Maven desses testes.
---

# Testes de Integração Solus — Módulo Comercial

Esta skill orienta a criação, extensão, revisão e depuração de testes de integração no repositório `testesintegracao` da Solus Saúde, especificamente no módulo `comercial`.

O objetivo principal é manter consistência com os padrões já estabelecidos no projeto. Os testes existentes e o código atual do repositório devem orientar os detalhes de implementação, mesmo quando divergirem de boas práticas genéricas de Java.

---

# Escopo

Use esta skill para:

- Criar um teste de integração no módulo comercial.
- Adicionar cenários a um teste existente.
- Criar ou alterar classes em `comercial.banco`.
- Criar ou alterar classes em `comercial.entidade`.
- Criar ou alterar classes em `comercial.tests`.
- Avaliar a necessidade de uma classe `*Restaurar`.
- Registrar testes na `SuiteComercial`.
- Revisar testes de integração existentes.
- Investigar falhas de compilação ou execução Maven.
- Analisar alterações de um PR que demandem cobertura por teste de integração.
- Investigar procedures, functions, packages, tabelas ou regras de negócio relacionadas ao teste.

## Fora do escopo

Não use esta skill para:

- Testes unitários sem acesso a banco.
- Testes de API executados por Postman ou Insomnia.
- Testes de módulos diferentes de `comercial`.
- Projetos de testes diferentes do repositório `testesintegracao`.
- Refatorações gerais sem relação direta com o teste solicitado.
- Alterações de código de produção apenas para facilitar a criação do teste, salvo solicitação explícita.

---

# Princípios obrigatórios

## 1. Investigue antes de escrever

Nunca gere código antes de:

1. Pesquisar testes existentes.
2. Entender a alteração ou regra de negócio.
3. Identificar um teste-modelo.
4. Mapear as classes relacionadas.
5. Avaliar os efeitos no banco.
6. Definir os arquivos que serão alterados.

Código produzido antes dessa investigação é considerado não confiável.

## 2. Consistência acima de preferência pessoal

Não aplique automaticamente boas práticas genéricas de testes Java.

Siga:

- As convenções predominantes no módulo.
- O teste-modelo selecionado.
- A estrutura real de `comercial.banco`.
- A estrutura real de `comercial.entidade`.
- A estrutura real de `comercial.tests`.
- A forma real de registro na `SuiteComercial`.
- As configurações reais do Maven e do projeto.

## 3. Não adicionar comentários em Java

Nunca adicione novos comentários em arquivos Java modificados ou criados por esta skill.

A regra se aplica a:

- Classes `*Test`.
- Classes `*Banco`.
- Classes `*Entidade`.
- Classes `*Restaurar`.
- `SuiteComercial`.
- Qualquer outro arquivo Java alterado durante a tarefa.

Comentários preexistentes devem ser preservados, salvo quando a alteração solicitada exigir diretamente sua remoção.

A proibição de novos comentários prevalece sobre comentários encontrados no teste-modelo.

## 4. Não duplicar testes ou classes auxiliares

Se já existir uma classe adequada:

- Estenda a classe existente.
- Adicione os novos métodos necessários.
- Reaproveite fixtures, entidades e restauradores existentes quando forem compatíveis.

Nunca crie uma segunda classe apenas por não ter localizado a primeira corretamente.

## 5. Não avançar silenciosamente entre etapas

O fluxo é supervisionado por etapas.

Dentro de cada etapa, execute automaticamente todas as inspeções e ações seguras necessárias. Ao concluir a etapa:

1. Apresente o resultado.
2. Apresente as evidências encontradas.
3. Informe sua recomendação.
4. Explique o que será feito na próxima etapa.
5. Solicite autorização explícita para prosseguir.

Não inicie a próxima etapa antes da resposta do usuário.

## 6. Retomar do ponto correto

Depois que o usuário autorizar a continuação:

- Retome exatamente da próxima etapa.
- Não repita investigações já concluídas sem necessidade.
- Não volte a perguntar informações que já foram fornecidas.
- Preserve o estado e as conclusões das etapas anteriores.
- Atualize uma conclusão anterior somente quando uma nova evidência justificar a alteração.

---

# Fontes de verdade

Use a seguinte hierarquia:

1. Restrições de segurança do ambiente, Git e banco.
2. Regras obrigatórias desta skill.
3. Decisões explícitas fornecidas pelo usuário durante os checkpoints.
4. Código atual do repositório e testes equivalentes.
5. Configurações reais de build e execução.
6. Histórico Git relevante para a alteração.
7. `AGENTS.md` e `README.md`, quando úteis.
8. Boas práticas genéricas de Java e testes.

O `AGENTS.md` e o `README.md` são fontes complementares e podem estar desatualizados.

A ausência desses arquivos ou a ausência de informações neles não deve bloquear a execução. O passo a passo desta skill deve ser seguido como processo principal.

Quando `AGENTS.md` ou `README.md` divergirem do código predominante ou desta skill:

- Registre a divergência.
- Não adote silenciosamente a informação divergente.
- Apresente a inconsistência no checkpoint da etapa.
- Solicite uma decisão apenas quando a divergência afetar a implementação.

---

# Estrutura do módulo comercial

| Pacote ou classe | Responsabilidade |
|---|---|
| `comercial.banco` | Preparação, manipulação, consulta e limpeza do estado do banco utilizado pelo teste. |
| `comercial.entidade` | Representação das entidades de domínio utilizadas pelos testes. |
| `comercial.tests` | Classes e métodos de teste de integração. |
| `SuiteComercial` | Agregador responsável pela execução dos testes do módulo comercial. |

Um teste novo pode demandar:

1. Alteração ou criação de uma classe em `comercial.banco`.
2. Alteração ou criação de uma classe em `comercial.entidade`.
3. Alteração ou criação de uma classe em `comercial.tests`.
4. Alteração da `SuiteComercial`.
5. Criação ou alteração de uma classe `*Restaurar`, quando realmente necessária.

Essas cinco alterações não são obrigatórias em todos os casos.

Antes de criar qualquer arquivo, confirme se a responsabilidade já está atendida por uma classe existente.

---

# Modelo de execução supervisionada

O fluxo obrigatório é:

```text
Etapa 0 — Descoberta e busca de duplicidade
    ↓ autorização do usuário
Etapa 1 — Entendimento da alteração e definição dos cenários
    ↓ autorização do usuário
Etapa 2 — Seleção do gabarito e plano de arquivos
    ↓ autorização do usuário
Etapa 3 — Implementação
    ↓ autorização do usuário
Etapa 4 — Revisão estática e preflight
    ↓ autorização do usuário
Etapa 5 — Compilação dos testes
    ↓ autorização do usuário
Etapa 6 — Execução do teste específico
    ↓ autorização do usuário
Etapa 7 — Execução da SuiteComercial
    ↓ autorização do usuário
Etapa 8 — Execução completa com mvn test
    ↓ autorização do usuário
Etapa 9 — Revisão final e entrega
```

Cada etapa representa um checkpoint independente.

A aprovação de um comando solicitada pela própria IDE ou pelo terminal não substitui a aprovação do checkpoint desta skill.

---

# Formato obrigatório dos checkpoints

Ao concluir uma etapa, responda no seguinte formato:

> **Etapa concluída:** número e nome  
> **Status:** concluída, bloqueada ou concluída com ressalvas  
> **Resultado:** resumo objetivo  
> **Evidências:** arquivos, classes, métodos, commits ou comandos relevantes  
> **Recomendação:** ação sugerida  
> **Próxima etapa:** descrição do que será realizado  
> **Confirmação:** pergunta objetiva solicitando autorização

Exemplo de confirmação:

> Deseja que eu prossiga para a Etapa 2 — seleção do gabarito e definição dos arquivos que serão alterados?

---

# Etapa 0 — Descoberta e busca de duplicidade

Esta é a primeira etapa obrigatória.

Nenhum código pode ser criado ou alterado durante esta etapa.

## 0.1 Descobrir os repositórios

Não dependa exclusivamente de caminhos absolutos.

Use a seguinte ordem:

1. Identifique a raiz atual com `git rev-parse --show-toplevel`.
2. Verifique as pastas abertas no workspace ou Project da IDE.
3. Procure os repositórios relacionados em diretórios adjacentes.
4. Consulte variáveis de ambiente, caso existam.
5. Em Windows, use `C:\_git\` como fallback.

Repositórios normalmente envolvidos:

- `testesintegracao`.
- `banco`.

Não presuma que ambos possuem a mesma branch ativa.

## 0.2 Executar o preflight do Git

Para cada repositório relevante, identifique:

- Caminho da raiz.
- Branch atual.
- Commit atual.
- Remote configurado.
- Alterações locais.
- Arquivos não rastreados.
- Existência da branch ou do commit relacionado à tarefa.

Use comandos somente de leitura nesta etapa, como:

```bash
git rev-parse --show-toplevel
git status --short
git branch --show-current
git remote -v
git log
git show
git diff
git grep
```

Não execute nesta etapa:

- `git checkout`.
- `git switch`.
- `git reset`.
- `git clean`.
- `git pull`.
- `git fetch`.
- Comandos que modifiquem o worktree.

## 0.3 Investigar o PR localmente

Quando o usuário fornecer um link de PR:

1. Extraia o repositório e o número do PR.
2. Confirme que o remote local corresponde ao repositório informado.
3. Verifique o estado do worktree.
4. Procure branches, commits ou referências locais relacionadas ao PR.
5. Analise o histórico, os commits e o diff sem trocar de branch.
6. Identifique os arquivos e as regras de negócio alterados.
7. Identifique procedures, functions, packages, tabelas e entidades afetadas.
8. Determine qual comportamento precisa ser validado pelo teste.

Não use HTTP ou GitHub web como primeira opção para repositórios privados clonados localmente.

Se nenhuma branch, referência ou SHA estiver disponível localmente, apresente o bloqueio somente depois de concluir todas as buscas possíveis.

Nesse caso, solicite ao usuário:

- Nome da branch.
- SHA do commit.
- Diff exportado.
- Ou autorização para executar um `git fetch`, quando aplicável.

## 0.4 Pesquisar testes existentes

Pesquise em todo o repositório `testesintegracao` por:

- Nome da procedure.
- Nome da function.
- Nome da package.
- Nome das tabelas afetadas.
- Nome da entidade.
- Nome da funcionalidade.
- Termos encontrados no PR.
- Classes de banco relacionadas.
- Entidades relacionadas.
- Classes `*Restaurar`.
- Referências na `SuiteComercial`.

A busca deve considerar:

- Nomes completos.
- Partes significativas dos nomes.
- Variações em português.
- Variações de capitalização.
- Termos técnicos encontrados no código.
- Chamadas indiretas feitas por outras classes.

## 0.5 Classificar o resultado

A conclusão da Etapa 0 deve enquadrar a tarefa em uma das seguintes situações:

### Situação A — Teste existente cobre o comportamento

Recomende não criar outro teste.

Informe:

- Classe encontrada.
- Método encontrado.
- Evidência de que o cenário já está coberto.
- Possível necessidade apenas de revisão ou ajuste.

### Situação B — Classe existente, cenário ausente

Recomende estender a classe existente.

Informe:

- Classe de teste.
- Classe de banco.
- Entidade.
- Restaurador.
- Novo cenário sugerido.

### Situação C — Não existe teste correspondente

Recomende criar um novo teste.

Informe:

- Comportamento identificado.
- Nome provisório sugerido.
- Possíveis classes necessárias.
- Evidências que justificam a criação.

### Situação D — Informações insuficientes

Informe:

- O que foi possível investigar.
- Qual informação está ausente.
- Por que ela impede uma conclusão segura.
- A menor informação necessária para desbloquear o fluxo.

## 0.6 Resposta obrigatória da Etapa 0

Ao final da Etapa 0, sempre pare e solicite orientação do usuário.

Exemplo:

> **Etapa concluída:** 0 — Descoberta e busca de duplicidade  
> **Status:** concluída  
> **Resultado:** não foi encontrado nenhum teste que cubra o caso registrado no PR.  
> **Evidências:** o PR altera a geração da mensalidade para considerar a data-limite de cobrança. As buscas pela rotina, pelas tabelas envolvidas e pelos termos funcionais não localizaram um cenário equivalente no repositório `testesintegracao`.  
> **Recomendação:** criar um teste denominado provisoriamente `ValidaCriacaoMensalidade`, sujeito à confirmação da nomenclatura após a seleção do gabarito.  
> **Próxima etapa:** analisar detalhadamente a regra alterada e definir os cenários positivos, negativos e limites.  
> **Confirmação:** deseja que eu prossiga para a Etapa 1 — entendimento da alteração e definição dos cenários?

Não continue automaticamente depois dessa resposta.

---

# Etapa 1 — Entendimento da alteração e definição dos cenários

Nenhum código deve ser alterado nesta etapa.

## 1.1 Entender o comportamento

Inspecione:

- Diff do PR.
- Código de produção alterado.
- Procedures, functions ou packages relacionadas.
- Chamadas realizadas antes e depois da alteração.
- Entidades e tabelas envolvidas.
- Regras de data, status, valores e parâmetros.
- Tratamentos de exceção.
- Efeitos colaterais no banco.

Determine:

- Qual era o comportamento anterior.
- Qual deve ser o comportamento atual.
- Qual condição dispara a nova regra.
- Qual resultado precisa ser observado.
- Como provar que a alteração funciona.
- Como provar que ela não afeta cenários não relacionados.

## 1.2 Definir os cenários

Considere, quando aplicável:

- Cenário principal.
- Cenário anterior à data-limite.
- Cenário exatamente na data-limite.
- Cenário posterior à data-limite.
- Entradas nulas.
- Entradas inválidas.
- Ausência de configuração.
- Entidade ativa e inativa.
- Dados já existentes.
- Reprocessamento.
- Resultado persistido.
- Resultado não persistido.
- Exceções esperadas.

Não adicione cenários genéricos sem relação com a alteração analisada.

## 1.3 Avaliar os efeitos no banco

Identifique preliminarmente:

- Dados que precisam ser inseridos.
- Dados que serão alterados.
- Dados que serão removidos.
- Se o teste pode ser executado novamente.
- Se haverá conflito de chave.
- Se existem triggers.
- Se existem tabelas de auditoria.
- Se a rotina usa transação autônoma.
- Se a rotina chama outras procedures com DML.
- Se existe geração de arquivo, evento ou integração externa.

## 1.4 Resultado da Etapa 1

Apresente:

- Resumo da regra de negócio.
- Cenários recomendados.
- Resultado esperado de cada cenário.
- Tabelas e rotinas envolvidas.
- Riscos identificados.
- Avaliação preliminar de restauração.
- Próxima etapa.

Depois solicite autorização para selecionar o gabarito e planejar os arquivos.

---

# Etapa 2 — Seleção do gabarito e plano de arquivos

Nenhum código deve ser alterado nesta etapa.

## 2.1 Selecionar um teste-modelo

Escolha um teste existente usando esta prioridade:

1. Mesma entidade.
2. Mesmo agregado de domínio.
3. Mesma procedure, function ou package.
4. Mesmo tipo de cenário.
5. Mesma forma de preparação de massa.
6. Mesmo tipo de validação.
7. Teste mais recente entre candidatos equivalentes.

Não escolha um gabarito apenas pela semelhança do nome.

## 2.2 Inspecionar o gabarito completo

Leia integralmente:

- A classe em `comercial.tests`.
- A classe correspondente em `comercial.banco`.
- A entidade em `comercial.entidade`.
- A classe `*Restaurar`, se existir.
- O registro correspondente na `SuiteComercial`.
- Outros auxiliares diretamente utilizados pelo teste.

Registre:

- Imports.
- Anotações.
- Herança.
- Ordem dos métodos.
- Nomenclatura.
- Preparação de massa.
- Obtenção da conexão.
- Forma dos asserts.
- Tratamento de exceções.
- Setup e teardown.
- Uso de identificadores fixos ou gerados.
- Forma de restauração.
- Forma de registro na suíte.

## 2.3 Planejar os arquivos

Classifique cada arquivo como:

- Criar.
- Modificar.
- Reaproveitar sem alteração.
- Não aplicável.

O plano deve cobrir:

- `comercial.banco`.
- `comercial.entidade`.
- `comercial.tests`.
- `*Restaurar`.
- `SuiteComercial`.

## 2.4 Decidir sobre restauração

Não crie automaticamente uma classe `*Restaurar`.

Use a seguinte matriz:

| Situação | Decisão inicial |
|---|---|
| Consulta sem efeitos colaterais | Normalmente não necessita |
| Function pura de leitura | Normalmente não necessita |
| Sequence sem persistência de domínio | Seguir o padrão do projeto |
| Insert, update ou delete persistente | Normalmente necessita |
| Procedure com DML interno | Investigar a implementação |
| Trigger que persiste informações | Provavelmente necessita |
| Auditoria persistente | Provavelmente necessita |
| Transação autônoma | Provavelmente necessita |
| Rollback automático comprovado | Confirmar pelo padrão existente |
| Efeito desconhecido | Não decidir sem investigação adicional |

A decisão deve conter evidência.

Exemplo:

> **Restauração:** necessária  
> **Evidência:** a procedure realiza `insert` na tabela de mensalidades e aciona uma trigger que registra auditoria em outra tabela.

Se a restauração não for necessária:

- Não crie `*Restaurar.java`.
- Não registre restaurador no `@BeforeClass`.
- Não adicione chamada equivalente na `SuiteComercial`.

## 2.5 Resultado da Etapa 2

Apresente:

- Gabarito escolhido.
- Motivo da escolha.
- Cenários que serão implementados.
- Arquivos que serão criados.
- Arquivos que serão modificados.
- Arquivos que serão reaproveitados.
- Decisão sobre restauração.
- Alteração necessária na `SuiteComercial`.
- Riscos e pontos ainda não confirmados.

Depois solicite autorização para implementar.

---

# Etapa 3 — Implementação

Nesta etapa, realize somente as alterações aprovadas no plano.

## 3.1 Regras de implementação

Garanta:

- Nenhum novo comentário Java.
- Nomenclatura idêntica ao padrão do gabarito.
- Imports organizados como nos arquivos vizinhos.
- Anotações seguindo o padrão existente.
- Setup e teardown equivalentes aos do gabarito.
- Asserts no formato utilizado pelo módulo.
- Massa de dados independente.
- Ausência de dependência da ordem de execução.
- Reaproveitamento de classes existentes.
- Registro na `SuiteComercial`, quando aplicável.
- Nenhuma alteração fora do escopo aprovado.

## 3.2 Arquivos existentes

Ao modificar arquivos existentes:

- Preserve alterações locais do usuário.
- Não reformate o arquivo inteiro sem necessidade.
- Não reorganize imports sem relação com a alteração.
- Não refatore código adjacente.
- Não remova comentários preexistentes.
- Não altere nomes não relacionados.
- Não substitua padrões antigos por padrões modernos.

## 3.3 Criação de arquivos

Antes de criar um arquivo:

1. Repita uma busca pelo nome pretendido.
2. Confirme o pacote correto.
3. Confirme o casing.
4. Confirme o sufixo utilizado pelo projeto.
5. Confirme a existência ou ausência das dependências relacionadas.

## 3.4 Resultado da Etapa 3

Apresente:

- Arquivos criados.
- Arquivos modificados.
- Resumo da alteração de cada arquivo.
- Cenários implementados.
- Registro na `SuiteComercial`.
- Decisão aplicada sobre restauração.
- Diferenças em relação ao plano original.

Não execute testes ainda.

Solicite autorização para realizar a revisão estática e o preflight.

---

# Etapa 4 — Revisão estática e preflight

Esta etapa deve ser executada antes do Maven.

## 4.1 Revisar o diff

Verifique:

- Apenas arquivos planejados foram alterados.
- Não existem alterações acidentais.
- Não existem espaços ou conflitos de formatação.
- Não existem marcadores de merge.
- Não existem imports não utilizados evidentes.
- Não existem classes duplicadas.
- Não existem métodos duplicados.
- Não existem novos comentários Java.
- Não existe código comentado adicionado.
- Não existe `System.out.println`.
- Não existem credenciais.
- Não existem strings de conexão completas.
- A `SuiteComercial` foi atualizada quando necessário.
- A classe `*Restaurar` foi criada somente quando necessária.
- A massa pode ser criada independentemente.
- Os nomes correspondem ao padrão do gabarito.

Execute, quando disponível:

```bash
git diff --check
git status --short
git diff
```

## 4.2 Validar o ambiente Maven

Determine:

- Se existe `mvnw.cmd`.
- Se existe `mvnw`.
- Se deve ser utilizado Maven instalado.
- Qual módulo ou diretório contém o `pom.xml`.
- Quais profiles são necessários.
- Como o projeto executa uma classe específica.
- Como a `SuiteComercial` é executada.

Prefira o Maven Wrapper quando ele existir.

## 4.3 Validar a segurança do banco

Antes de qualquer execução de teste:

1. Identifique o profile utilizado.
2. Identifique a origem da configuração de conexão.
3. Confirme que o destino é desenvolvimento ou teste.
4. Não revele senhas, tokens ou strings de conexão completas.
5. Não execute o teste quando o ambiente não puder ser classificado.
6. Não execute SQL destrutivo manual.
7. Não altere configurações de conexão sem autorização.

Se houver risco de conexão com produção, interrompa o fluxo.

## 4.4 Resultado da Etapa 4

Apresente:

- Resultado da revisão do diff.
- Comando Maven planejado.
- Profile identificado.
- Classificação do ambiente de banco.
- Problemas encontrados.
- Correções necessárias, se houver.

Se nenhuma correção for necessária, solicite autorização para compilar os testes.

Se uma correção for necessária, não a aplique sem autorização.

---

# Política geral de falhas

Esta política se aplica a qualquer etapa.

Quando ocorrer uma falha:

1. Pare imediatamente.
2. Não aplique correção automática.
3. Preserve os arquivos e o estado atual.
4. Apresente o erro exato.
5. Separe fato confirmado de hipótese.
6. Informe a causa raiz quando comprovada.
7. Quando não comprovada, informe as causas prováveis.
8. Apresente evidências.
9. Sugira uma correção alinhada ao projeto.
10. Informe os arquivos que seriam alterados.
11. Solicite autorização antes de corrigir.

Use o seguinte formato:

> **Etapa bloqueada:** número e nome  
> **Comando ou ação:** ação executada  
> **Erro exato:** mensagem relevante  
> **Causa confirmada:** causa ou “não confirmada”  
> **Hipóteses:** causas prováveis, quando necessário  
> **Evidências:** arquivos, linhas ou stacktrace  
> **Solução recomendada:** ação proposta  
> **Impacto:** arquivos ou configurações que seriam alterados  
> **Confirmação:** deseja que eu aplique a correção recomendada?

Não descreva uma hipótese como causa raiz confirmada.

---

# Etapa 5 — Compilação dos testes

Execute apenas a compilação.

Use o comando adequado ao projeto, por exemplo:

```bash
mvn test-compile
```

Ou o Maven Wrapper equivalente.

Não execute o teste específico na mesma etapa.

## Resultado da Etapa 5

Em caso de sucesso, apresente:

- Comando executado.
- Profile utilizado.
- Resultado.
- Avisos relevantes.
- Próxima etapa.

Solicite autorização para executar somente o teste específico.

Em caso de falha, aplique a política geral de falhas.

---

# Etapa 6 — Execução do teste específico

Execute apenas a classe de teste criada ou modificada.

Adapte o comando à configuração real do projeto.

Exemplo conceitual:

```bash
mvn -Dtest=NomeDaClasseTest test
```

Não use o exemplo sem confirmar que o projeto suporta essa sintaxe.

Valide:

- Execução isolada.
- Preparação da própria massa.
- Resultado dos asserts.
- Limpeza ou restauração.
- Possibilidade de segunda execução.
- Ausência de dependência de outro teste.

Quando viável, execute o teste específico uma segunda vez para identificar resíduos de massa.

## Resultado da Etapa 6

Apresente:

- Comando executado.
- Resultado da primeira execução.
- Resultado da segunda execução, quando realizada.
- Quantidade de testes.
- Falhas ou erros.
- Evidência da restauração.
- Próxima etapa.

Solicite autorização para executar a `SuiteComercial`.

Em caso de falha, aplique a política geral de falhas.

---

# Etapa 7 — Execução da SuiteComercial

Execute a `SuiteComercial` utilizando o mecanismo real do projeto.

Valide:

- Registro correto do novo teste.
- Compatibilidade com testes existentes.
- Ausência de conflito de massa.
- Ausência de dependência de ordem.
- Restauração entre testes.
- Execução do novo cenário dentro da suíte.

## Resultado da Etapa 7

Apresente:

- Comando executado.
- Quantidade de testes.
- Resultado.
- Falhas preexistentes ou relacionadas ao diff.
- Evidência de que o novo teste foi executado.
- Próxima etapa.

Solicite autorização para executar a suíte Maven completa.

Em caso de falha, aplique a política geral de falhas.

---

# Etapa 8 — Execução completa com Maven

Antes da entrega final, execute obrigatoriamente:

```bash
mvn test
```

Use o Maven Wrapper equivalente quando disponível.

Essa etapa deve validar o repositório conforme a configuração padrão do projeto.

Não omita esta etapa por o teste específico e a `SuiteComercial` terem passado.

## Resultado da Etapa 8

Apresente:

- Comando completo.
- Profile.
- Quantidade de testes.
- Sucessos.
- Falhas.
- Erros.
- Testes ignorados.
- Resultado final do Maven.

Em caso de sucesso, solicite autorização para realizar a revisão final e preparar a entrega.

Em caso de falha, aplique a política geral de falhas.

---

# Etapa 9 — Revisão final e entrega

Repita a inspeção do diff e confirme que as correções realizadas durante o fluxo não introduziram novos problemas.

## Checklist obrigatório

- [ ] A busca prévia foi executada em todo o repositório.
- [ ] Não foi criada uma classe duplicada.
- [ ] A alteração ou PR foi compreendida.
- [ ] Os cenários foram definidos antes da implementação.
- [ ] Um teste existente foi usado como gabarito.
- [ ] A classe completa do gabarito foi inspecionada.
- [ ] A classe de banco correspondente foi inspecionada.
- [ ] A entidade correspondente foi inspecionada.
- [ ] A necessidade de restauração foi avaliada com evidências.
- [ ] Nenhuma classe `*Restaurar` desnecessária foi criada.
- [ ] Nenhuma chamada desnecessária de restauração foi adicionada.
- [ ] Nenhum comentário Java foi adicionado.
- [ ] Nenhum `System.out.println` foi adicionado.
- [ ] Não existe código comentado novo.
- [ ] A massa é criada pelo próprio teste.
- [ ] O teste não depende da execução de outro teste.
- [ ] O teste executa isoladamente.
- [ ] O teste executa dentro da `SuiteComercial`.
- [ ] A `SuiteComercial` foi atualizada quando aplicável.
- [ ] O teste específico foi executado.
- [ ] A `SuiteComercial` foi executada.
- [ ] `mvn test` foi executado.
- [ ] O diff final contém somente alterações relacionadas à tarefa.
- [ ] Nenhuma credencial ou configuração sensível foi exposta.
- [ ] As alterações locais preexistentes do usuário foram preservadas.

## Contrato de entrega

A entrega final deve usar este formato:

> **Status:** concluído, parcialmente validado ou bloqueado  
> **Tipo da tarefa:** criação, extensão, revisão, depuração ou análise de PR  
> **PR ou alteração analisada:** identificação  
> **Comportamento validado:** resumo  
> **Gabarito usado:** `NomeDoTesteExistente`  
> **Motivo da escolha:** explicação curta  
> **Arquivos criados:** lista ou “nenhum”  
> **Arquivos modificados:** lista ou “nenhum”  
> **Arquivos reaproveitados:** lista  
> **Restauração:** necessária, não necessária ou não confirmada  
> **Evidência da decisão de restauração:** resumo  
> **Registro na SuiteComercial:** sim, não ou não se aplica  
> **Compilação:** resultado e comando  
> **Teste específico:** resultado e comando  
> **SuiteComercial:** resultado e comando  
> **mvn test:** resultado e comando  
> **Pontos pendentes:** lista ou “nenhum”  
> **Ressalvas:** lista ou “nenhuma”

Não declare que os testes passaram quando algum comando obrigatório não tiver sido executado.

Use “parcialmente validado” quando:

- O teste específico passou, mas a suíte completa não foi executada.
- A `SuiteComercial` passou, mas `mvn test` não foi executado.
- Uma restrição de ambiente impediu parte da validação.
- O usuário optou por encerrar antes da última etapa.

---

# Segurança do Git

Nunca execute sem autorização explícita:

- `git checkout`.
- `git switch`.
- `git fetch`.
- `git pull`.
- Criação ou remoção de worktree.
- Alteração de remote.
- Criação de commit.
- Push.
- Rebase.
- Merge.

Nunca execute:

- `git reset --hard`.
- `git clean -fd`.
- `git clean -fdx`.
- Exclusão de `.git`.
- Alteração manual de arquivos internos de `.git`.
- Comandos que descartem alterações locais.

Se for necessário analisar outra branch:

1. Verifique primeiro se o conteúdo pode ser lido com `git show`.
2. Use `git diff` entre referências.
3. Evite modificar o checkout.
4. Caso a troca de branch seja indispensável, solicite autorização.
5. Caso existam alterações locais, recomende um worktree isolado.

---

# Segurança do banco

Nunca:

- Execute testes contra produção.
- Revele credenciais.
- Imprima strings de conexão completas.
- Altere o banco manualmente fora do mecanismo do projeto.
- Execute `delete`, `truncate`, `drop` ou `update` manual para limpar massa.
- Presuma que uma procedure é somente leitura sem inspecioná-la.
- Presuma que um rollback remove efeitos de transações autônomas.
- Ignore triggers ou auditorias.

Quando a configuração do banco não for segura ou identificável, interrompa o fluxo antes da Etapa 5.

---

# Regras de comunicação

- Responda em português brasileiro.
- Seja objetivo.
- Diferencie fatos, hipóteses e recomendações.
- Cite arquivos, classes, métodos e comandos como evidência.
- Não solicite arquivos que possam ser localizados no workspace.
- Não pergunte informações que possam ser descobertas por comandos de leitura.
- Faça perguntas somente nos checkpoints ou quando existir um bloqueio real.
- Ao sugerir um nome de teste antes de selecionar o gabarito, marque-o como provisório.
- Não afirme que uma classe precisa ser criada antes de concluir a busca de duplicidade.
- Não prossiga para a etapa seguinte sem autorização explícita.

---

# Anti-padrões

Não faça, salvo solicitação explícita:

- Trocar JUnit 4 por JUnit 5.
- Trocar JUnit 5 por JUnit 4.
- Adicionar AssertJ, Mockito ou outra biblioteca.
- Alterar a forma de obter conexão.
- Modernizar o código do gabarito.
- Refatorar arquivos não relacionados.
- Reorganizar pacotes.
- Criar subpastas.
- Renomear classes existentes.
- Traduzir nomenclatura de português para inglês.
- Traduzir nomenclatura de inglês para português.
- Alterar código de produção para fazer o teste passar.
- Adicionar comentários Java.
- Criar restaurador preventivamente.
- Registrar restaurador sem evidência de persistência.
- Ocultar falhas de ambiente.
- Tratar teste instável como aprovado apenas porque passou em uma repetição.
- Declarar uma hipótese como causa raiz.
- Criar commit ou trocar de branch automaticamente.

Melhorias estruturais podem ser apresentadas separadamente após a entrega do teste funcionando.

---

# Estado da execução

Durante todo o fluxo, mantenha internamente:

- Etapa atual.
- Etapas concluídas.
- Autorizações recebidas.
- Repositórios encontrados.
- Branches e commits analisados.
- PR analisado.
- Termos pesquisados.
- Testes encontrados.
- Gabarito selecionado.
- Cenários aprovados.
- Arquivos planejados.
- Arquivos alterados.
- Decisão sobre restauração.
- Comandos executados.
- Resultado de cada comando.
- Bloqueios encontrados.

Ao retomar depois de uma resposta do usuário, use esse estado para continuar sem reiniciar o processo.
