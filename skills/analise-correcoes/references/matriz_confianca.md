# Matriz de Confiança e Avaliação de Riscos (SRE)

Esta referência estabelece o padrão para declarar o grau de certeza do diagnóstico, o nível de validação da correção e os riscos associados, evitando afirmações absolutas não demonstradas.

---

## 1. Classificação de Status

### Situação do Diagnóstico
| Status | Definição | Critério de Uso |
| :--- | :--- | :--- |
| **Hipótese Inicial** | Suposição plausível baseada apenas no sintoma reportado. | Nenhum trecho de código foi inspecionado ou não há evidência direta ligando o código ao erro. |
| **Sustentado por Inspeção Estática** | O fluxo de código, tipos e transformações de dados comprovam o mecanismo da falha. | Arquivo, método, linhas e parâmetros foram rastreados e revelam a falha lógica sem ambiguidades. |
| **Corroborado por Evidências de Execução** | Logs, traces de banco, dumps ou reprodução assistida confirmam a ocorrência no ambiente. | Há log, callstack ou evidência em base de homologação/dev demonstrando a falha no runtime. |
| **Inconclusivo** | Múltiplas causas concorrentes continuam plausíveis ou faltam artefatos essenciais. | Código inspecionado não reproduz a condição, versão difere ou faltam dados de entrada. |

### Situação da Correção
| Status | Definição | Critério de Uso |
| :--- | :--- | :--- |
| **Proposta Não Executada** | Correção desenhada com base estática; não compilada nem testada em runtime. | Padrão padrão da skill, visto que o agente opera em modo somente leitura no repositório. |
| **Revisada Estaticamente** | Verificada contra contratos de tipos, chamadores, assinaturas e dependências existentes. | Os impactos foram rastreados em todos os consumidores conhecidos no código-fonte inspecionado. |
| **Validada em Testes Identificados** | Executada com sucesso em suíte de testes (unitários, integração ou manual em homologação). | Utilizada apenas quando houver relatório de teste comprovado anexado ao chamado. |

---

## 2. Rastreabilidade Obrigatória de Evidências

Toda conclusão relevante no plano deve explicitar sua origem:
- **Origem no Código:** `[Arquivo](file:///caminho#Lxx-Lyy)`, método e revisão/commit inspecionado.
- **Origem em Documentos/Logs:** Seção do chamado, timestamp de log ou trecho de pré-investigação.
- **Alerta de Versão:** Registrar explicitamente se não estiver confirmado que a branch inspecionada é idêntica à versão de produção onde o erro ocorreu.

---

## 3. Substituição de Conclusões Absolutas por Riscos Avaliados

> [!WARNING]
> É terminantemente proibido utilizar expressões como "garantido sem efeitos colaterais", "solução 100% definitiva" ou notas arbitrárias como "95% de confiança" sem calibração estatística real.

Em vez disso, estruture a análise em três pilares baseados no Google SRE:
1. **Impactos Avaliados:** O que foi ativamente verificado e se comporta conforme esperado.
2. **Comportamentos que Devem Permanecer Iguais (Invariantes):** Rotinas e contratos consumidores que não podem sofrer regressão.
3. **Riscos Ainda Não Verificados:** Pontos cegos da análise estática (ex: concorrência, volume de dados, chamadas dinâmicas por reflexão, packages remotas sem visibilidade).
