# Boas Práticas e Diretrizes de Arquitetura por Tecnologia

Este guia serve como referência para validar a conformidade das propostas de correção.

---

## 1. Delphi (HSS - Arquitetura em Camadas)

- **Separação de Responsabilidades:**
  - `view/`: Responsável apenas pela interface gráfica, eventos de formulário e binding simples. Não deve conter regras de negócio complexas ou consultas SQL diretas.
  - `controller/` / `facade/`: Orquestra o fluxo de dados entre a View e a camada de negócio.
  - `model/` / `entity/`: Representação dos dados de domínio e regras de negócio.
  - `datamodule/`: Componentes de acesso a dados, queries e conexões.
- **Gerenciamento de Memória e Recursos:**
  - Todo objeto instanciado manualmente deve ser destruído dentro de um bloco `try..finally`.
  - Preferência por `FreeAndNil(Objeto)` para evitar referências nulas pendentes (dangling pointers).
- **Tratamento de Exceções:**
  - Capturar exceções específicas onde necessário e repassar ou logar adequadamente sem silenciar erros de sistema.

---

## 2. PL/SQL (Oracle)

- **Transações:**
  - Evitar comandos `COMMIT` ou `ROLLBACK` dentro de procedures/packages internas reutilizáveis (o controle transacional deve pertencer ao chamador/camada de serviço).
- **Cursores e Performance:**
  - Fechar cursores explícitos no bloco `EXCEPTION` ou utilizar cursores `FOR` implícitos quando apropriado.
  - Evitar queries desnecessárias dentro de loops (usar bulk collect / forall quando aplicável).
- **Tipagem:**
  - Utilizar `%TYPE` e `%ROWTYPE` para garantir compatibilidade com as tabelas de banco.

---

## 3. React / Front-End

- **Hooks e Ciclo de Vida:**
  - Dependências completas e corretas no array do `useEffect`.
  - Evitar mutação direta de estado (sempre utilizar funções de atualização `setState`).
- **Renderização e Performance:**
  - Usar `useMemo` e `useCallback` para cálculos pesados e referências de callbacks passadas a componentes filhos otimizados.

---

## 4. PHP

- **Padrões de Código:**
  - Seguir padrões PSR e princípios SOLID.
  - Validação rigorosa de tipos de entrada e saída.
  - Tratamento adequado de exceções via `try..catch` sem mascarar erros fatais.
